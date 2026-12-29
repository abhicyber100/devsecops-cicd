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

echo "[1/3] Updating Kubernetes deployment..."

kubectl set image deployment/"$DEPLOYMENT" \
    "$DEPLOYMENT"="$IMAGE:$IMAGE_TAG" \
    -n "$NAMESPACE"

echo "[2/3] Waiting for rollout..."

kubectl rollout status deployment/"$DEPLOYMENT" \
    -n "$NAMESPACE" \
    --timeout=120s

echo "[3/3] Deployment successful!"

kubectl get pods -n "$NAMESPACE"
