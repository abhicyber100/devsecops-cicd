#!/bin/bash

set -euo pipefail

NAMESPACE="devsecops"
DEPLOYMENT="devsecops-api"
CONTAINER="devsecops-api"
IMAGE="ghcr.io/abhicyber100/devsecops-api"
LOCAL_PORT=18080
HEALTH_URL="http://127.0.0.1:${LOCAL_PORT}/health"

PORT_FORWARD_PID=""

cleanup() {
    if [ -n "$PORT_FORWARD_PID" ]; then
        kill "$PORT_FORWARD_PID" 2>/dev/null || true
        wait "$PORT_FORWARD_PID" 2>/dev/null || true
    fi
}

trap cleanup EXIT

if [ -z "${1:-}" ]; then
    echo "Usage: ./scripts/deploy.sh <image-tag>"
    exit 1
fi

IMAGE_TAG="$1"
NEW_IMAGE="$IMAGE:$IMAGE_TAG"

PREVIOUS_IMAGE=$(kubectl get deployment "$DEPLOYMENT" \
    -n "$NAMESPACE" \
    -o jsonpath="{.spec.template.spec.containers[?(@.name=='$CONTAINER')].image}")

if [ -z "$PREVIOUS_IMAGE" ]; then
    echo "[ERROR] Could not determine current image."
    exit 1
fi

echo "[INFO] Current image: $PREVIOUS_IMAGE"
echo "[INFO] New image: $NEW_IMAGE"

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

echo "[1/4] Updating Kubernetes deployment..."

if ! kubectl set image deployment/"$DEPLOYMENT" \
    "$CONTAINER"="$NEW_IMAGE" \
    -n "$NAMESPACE"; then
    echo "[ERROR] Failed to update deployment."
    exit 1
fi

echo "[2/4] Waiting for deployment rollout..."

if ! kubectl rollout status deployment/"$DEPLOYMENT" \
    -n "$NAMESPACE" --timeout=120s; then
    echo "[ERROR] Deployment rollout failed!"
    rollback
fi

echo "[3/4] Starting temporary port-forward..."

kubectl port-forward deployment/"$DEPLOYMENT" \
    -n "$NAMESPACE" "${LOCAL_PORT}:8000" \
    >/tmp/devsecops-port-forward.log 2>&1 &

PORT_FORWARD_PID=$!

READY=false

for i in {1..20}; do
    if curl --fail --silent "$HEALTH_URL" >/dev/null; then
        READY=true
        break
    fi
    sleep 1
done

if [ "$READY" != "true" ]; then
    echo "[ERROR] Application health check failed!"
    cat /tmp/devsecops-port-forward.log
    rollback
fi

echo "[SUCCESS] Application health check passed."

echo
echo "[4/4] Deployment successful!"

kubectl get pods -n "$NAMESPACE"

echo "[SUCCESS] Deployment completed successfully!"
