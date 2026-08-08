#!/bin/bash
# Synthetic Monitoring — Periodic health checks from external perspective
# Run via cron: */5 * * * * /path/to/synthetic-monitor.sh

set -euo pipefail

BASE_URL="${1:-http://localhost:8000}"
FRONTEND_URL="${2:-http://localhost:3100}"
LOG_FILE="/var/log/betvision/synthetic-monitor.log"
ALERT_WEBHOOK="${ALERT_WEBHOOK:-}"

mkdir -p "$(dirname "$LOG_FILE")"

echo "=== Synthetic Monitor $(date) ===" >> "$LOG_FILE"

# 1. Health check
if curl -sf "${BASE_URL}/health" > /dev/null 2>&1; then
  echo "✅ Health check: OK" >> "$LOG_FILE"
else
  echo "❌ Health check: FAILED" >> "$LOG_FILE"
  send_alert "Health check failed for ${BASE_URL}/health"
fi

# 2. API endpoints
ENDPOINTS=(
  "GET /api/v1/catalog/countries"
  "GET /api/v1/catalog/competitions"
  "GET /api/v1/catalog/matches?page_size=1"
  "GET /api/v1/opportunities/dashboard"
)

for endpoint in "${ENDPOINTS[@]}"; do
  method=$(echo "$endpoint" | cut -d' ' -f1)
  path=$(echo "$endpoint" | cut -d' ' -f2-)
  
  start=$(date +%s%N)
  if [ "$method" = "GET" ]; then
    status=$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 "${BASE_URL}${path}" 2>/dev/null || echo "000")
  fi
  elapsed=$(( ($(date +%s%N) - start) / 1000000 ))
  
  if [ "$status" = "200" ]; then
    echo "  ✅ ${method} ${path}: ${status} (${elapsed}ms)" >> "$LOG_FILE"
  else
    echo "  ❌ ${method} ${path}: ${status} (${elapsed}ms)" >> "$LOG_FILE"
    send_alert "Endpoint ${method} ${path} returned ${status}"
  fi
done

# 3. Frontend check
if curl -sf --max-time 10 "${FRONTEND_URL}" > /dev/null 2>&1; then
  echo "✅ Frontend: OK" >> "$LOG_FILE"
else
  echo "❌ Frontend: FAILED" >> "$LOG_FILE"
  send_alert "Frontend unreachable at ${FRONTEND_URL}"
fi

# 4. Database check (via health dashboard)
DB_STATUS=$(curl -sf "${BASE_URL}/api/v1/health-dashboard" | python3 -c "import sys,json;d=json.load(sys.stdin);print(d['services']['database']['status'])" 2>/dev/null || echo "unknown")
echo "  DB Status: ${DB_STATUS}" >> "$LOG_FILE"

if [ "$DB_STATUS" != "healthy" ]; then
  send_alert "Database status: ${DB_STATUS}"
fi

# 5. Latency check
LATENCY=$(curl -s -o /dev/null -w "%{time_total}" --max-time 10 "${BASE_URL}/api/v1/catalog/countries" 2>/dev/null || echo "0")
LATENCY_MS=$(echo "$LATENCY * 1000" | bc 2>/dev/null || echo "0")
if (( $(echo "$LATENCY_MS > 2000" | bc -l) )); then
  send_alert "High latency: ${LATENCY_MS}ms for countries endpoint"
fi

echo "" >> "$LOG_FILE"

# ── Alert function ──────────────────────────────────────────────────────
send_alert() {
  local message="$1"
  echo "🚨 ALERT: ${message}" >> "$LOG_FILE"
  
  if [ -n "$ALERT_WEBHOOK" ]; then
    curl -sf -X POST "$ALERT_WEBHOOK" \
      -H "Content-Type: application/json" \
      -d "{\"text\":\"🚨 BetVision Alert: ${message}\"}" > /dev/null 2>&1 || true
  fi
}
