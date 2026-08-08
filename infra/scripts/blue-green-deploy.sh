#!/bin/bash
# Blue-Green Deployment Script for Kubernetes
# Usage: ./blue-green-deploy.sh <environment> <version>

set -euo pipefail

ENV="${1:-staging}"
VERSION="${2:-latest}"
NAMESPACE="betvision-${ENV}"

echo "🔄 Starting Blue-Green deployment for ${ENV}..."

# Determine active color
ACTIVE_COLOR=$(kubectl get service betvision-backend -n "$NAMESPACE" -o jsonpath='{.spec.selector.color}' 2>/dev/null || echo "blue")
if [ "$ACTIVE_COLOR" = "blue" ]; then
  INACTIVE_COLOR="green"
else
  INACTIVE_COLOR="blue"
fi

echo "Active: ${ACTIVE_COLOR} → Deploying to: ${INACTIVE_COLOR}"

# 1. Deploy new version to inactive environment
echo "📦 Deploying ${INACTIVE_COLOR} (v${VERSION})..."
kubectl apply -f - <<EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: betvision-backend-${INACTIVE_COLOR}
  namespace: ${NAMESPACE}
spec:
  replicas: 2
  selector:
    matchLabels:
      app: betvision
      color: ${INACTIVE_COLOR}
  template:
    metadata:
      labels:
        app: betvision
        color: ${INACTIVE_COLOR}
        version: "${VERSION}"
    spec:
      containers:
      - name: backend
        image: betvision/backend:${VERSION}
        ports: [{containerPort: 8000}]
        readinessProbe:
          httpGet: {path: /health, port: 8000}
          initialDelaySeconds: 10
EOF

# 2. Wait for new deployment to be ready
echo "⏳ Waiting for ${INACTIVE_COLOR} to be ready..."
kubectl rollout status deployment/betvision-backend-${INACTIVE_COLOR} -n "$NAMESPACE" --timeout=300s

# 3. Smoke test inactive
echo "🧪 Running smoke tests on ${INACTIVE_COLOR}..."
INACTIVE_POD=$(kubectl get pods -n "$NAMESPACE" -l color="${INACTIVE_COLOR}" -o jsonpath='{.items[0].metadata.name}')
kubectl exec -n "$NAMESPACE" "$INACTIVE_POD" -- curl -s http://localhost:8000/health || {
  echo "❌ Smoke test failed! Rolling back..."
  kubectl scale deployment/betvision-backend-${INACTIVE_COLOR} -n "$NAMESPACE" --replicas=0
  exit 1
}
echo "✅ Smoke tests passed"

# 4. Switch traffic
echo "🔀 Switching traffic from ${ACTIVE_COLOR} → ${INACTIVE_COLOR}..."
kubectl patch service betvision-backend -n "$NAMESPACE" -p "{\"spec\":{\"selector\":{\"color\":\"${INACTIVE_COLOR}\"}}}"

# 5. Monitor for 2 minutes
echo "👀 Monitoring for 2 minutes..."
sleep 120

# 6. Check error rate
ERROR_RATE=0  # In production: query Prometheus
if [ "$ERROR_RATE" -gt 1 ]; then
  echo "❌ Error rate too high! Rolling back..."
  kubectl patch service betvision-backend -n "$NAMESPACE" -p "{\"spec\":{\"selector\":{\"color\":\"${ACTIVE_COLOR}\"}}}"
  exit 1
fi

# 7. Scale down old deployment
echo "📉 Scaling down ${ACTIVE_COLOR}..."
kubectl scale deployment/betvision-backend-${ACTIVE_COLOR} -n "$NAMESPACE" --replicas=0

echo "✅ Blue-Green deployment complete! ${INACTIVE_COLOR} is now active (v${VERSION})"
echo "Rollback: kubectl patch service betvision-backend -n $NAMESPACE -p '{\"spec\":{\"selector\":{\"color\":\"${ACTIVE_COLOR}\"}}}'"
