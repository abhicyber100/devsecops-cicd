
#!/bin/bash

set -euo pipefail

NAMESPACE="devsecops"
DEPLOYMENT="devsecops-api"
CONTAINER="devsecops-api"
IMAGE="ghcr.io/abhicyber100/devsecops-api"
HEALTH_URL="http://127.0.0.1:8080/health"

if [ -z "${1:-}" ]; then
    echo "Usage: ./scripts/deploy.sh <image-tag>"
    exit 1
fi

IMAGE_TAG="$1"
NEW_IMAGE="$IMAGE:$IMAGE_TAG"

# Capture the currently deployed image
PREVIOUS_IMAGE=$(kubectl get deployment "$DEPLOYMENT" \
    -n "$NAMESPACE" \
    -o jsonpath="{.spec.template.spec.containers[?(@.name=='$CONTAINER')].image}")

if [ -z "$PREVIOUS_IMAGE" ]; then
    echo "[ERROR] Could not determine current image."
    exit 1
fi

echo "[INFO] Current image: $PREVIOUS_IMAGE"
echo "[INFO] New image: $NEW_IMAGE"

# Rollback function
rollback() {
    echo "[ROLLBACK] Restoring previous image..."

    if ! kubectl set image deployment/"$DEPLOYMENT" \
        "$CONTAINER"="$PREVIOUS_IMAGE" \
        -n "$NAMESPACE"; then
        echo "[CRITICAL] Failed to restore previous image!"
        exit 1
    fi

    if kubectl rollout status deployment/"$DEPLOYMENT" \
        -n "$NAMESPACE" --timeout=120s; then
        echo "[SUCCESS] Previous image restored."
    else
        echo "[CRITICAL] Rollback verification failed!"
        exit 1
    fi

    exit 1
}

# Deploy new image
echo "[1/4] Updating Kubernetes deployment..."

if ! kubectl set image deployment/"$DEPLOYMENT" \
    "$CONTAINER"="$NEW_IMAGE" \
    -n "$NAMESPACE"; then
    echo "[ERROR] Failed to update deployment."
    exit 1
fi

# Wait for rollout
echo "[2/4] Waiting for deployment rollout..."

if ! kubectl rollout status deployment/"$DEPLOYMENT" \
    -n "$NAMESPACE" --timeout=120s; then
    echo "[ERROR] Deployment rollout failed!"
    rollback
fi

# Application health check
echo "[3/4] Running application health check..."

if ! curl --fail --silent --show-error "$HEALTH_URL"; then
    echo
    echo "[ERROR] Application health check failed!"
    rollback
fi

# Deployment successful
echo
echo "[4/4] Deployment successful!"

kubectl get pods -n "$NAMESPACE"

echo "[SUCCESS] Deployment completed successfully!"

