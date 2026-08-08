# BetVision AI — Service Level Objectives (SLOs)

## Core SLOs

| Service | SLO | Measurement Window | SLI |
|---|---|---|---|
| **API Availability** | 99.9% | 30 days | `rate(200_responses) / rate(all_responses)` |
| **API Latency (p95)** | < 500ms | 30 days | `histogram_quantile(0.95, request_duration)` |
| **API Latency (p99)** | < 2s | 30 days | `histogram_quantile(0.99, request_duration)` |
| **Error Rate** | < 0.1% | 30 days | `rate(5xx_responses) / rate(all_responses)` |
| **Opportunity Generation** | < 5s (p95) | 30 days | `histogram_quantile(0.95, opportunity_generation_time)` |
| **Database Availability** | 99.95% | 30 days | `pg_isready` probe success rate |
| **Redis Availability** | 99.95% | 30 days | `redis-cli PING` success rate |

## Error Budget

| SLO | Monthly Error Budget | Current Burn Rate |
|---|---|---|
| 99.9% API Availability | 43.2 min downtime/month | Monitor in Grafana |
| 99.95% DB Availability | 21.6 min downtime/month | Monitor in Grafana |

**Policy**: If error budget is 50% consumed, freeze new deployments until stability restored.

## Monitoring

All SLOs monitored via:
- **Prometheus** metrics at `/metrics`
- **Grafana** dashboard (`docker/grafana-dashboard.json`)
- **AlertManager** rules for SLO burn rate alerts

## Reporting

Monthly SLO report auto-generated with:
- Compliance % vs target
- Error budget consumed
- Incident summary
- Improvement actions

## SLAs (Service Level Agreements)

| Tier | Response Time | Resolution Time | Availability SLA |
|---|---|---|---|
| **Free** | Best effort | Best effort | None |
| **Premium** | < 4 hours (business) | < 24 hours | 99.5% |
| **Enterprise** | < 1 hour (24/7) | < 4 hours | 99.9% |

## Escalation Matrix

| Severity | First Response | Escalation | Communication |
|---|---|---|---|
| P0 | 5 min | All hands | Status page + email |
| P1 | 15 min | On-call + TL | Status page |
| P2 | 1 hour | On-call | Status page |
| P3 | 24 hours | Next business day | Ticket |
