
#!/bin/bash

set -euo pipefail

NAMESPACE="devsecops"
DEPLOYMENT="devsecops-api"
IMAGE="ghcr.io/abhicyber100/devsecops-api"

if [ -z "${1:-}" ]; then
    echo "Usage: ./scripts/deploy.sh <image-tag>"
    exit 1
fi

IMAGE_TAG="$1"

echo "[1/4] Updating Kubernetes deployment..."

kubectl set image deployment/"$DEPLOYMENT" \
    "$DEPLOYMENT"="$IMAGE:$IMAGE_TAG" \
    -n "$NAMESPACE"

echo "[2/4] Waiting for deployment rollout..."

if ! kubectl rollout status deployment/"$DEPLOYMENT" \
    -n "$NAMESPACE" \
    --timeout=120s; then

    echo "[ERROR] Deployment failed!"
    echo "[3/4] Rolling back to previous revision..."

    if kubectl rollout undo deployment/"$DEPLOYMENT" \
        -n "$NAMESPACE"; then

        echo "[4/4] Verifying rollback..."

        if kubectl rollout status deployment/"$DEPLOYMENT" \
            -n "$NAMESPACE" \
            --timeout=120s; then
            echo "[SUCCESS] Rollback completed."
        else
            echo "[CRITICAL] Rollback verification failed!"
        fi
    else
        echo "[CRITICAL] Rollback command failed!"
    fi

    exit 1
fi

echo "[3/4] Deployment successful!"

kubectl get pods -n "$NAMESPACE"

echo "[4/4] Deployment completed successfully!"

