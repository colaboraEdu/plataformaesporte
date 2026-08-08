# BetVision AI — Capacity Planning Guide

## Current Infrastructure (MVP)

| Resource | Spec | Capacity |
|---|---|---|
| Backend | 1 CPU, 512MB | ~50 concurrent users |
| PostgreSQL | db.t3.medium, 50GB | ~10K matches, ~1M odds |
| Redis | cache.t3.micro, 1GB | ~100K keys |
| Frontend | 1 CPU, 256MB | ~100 concurrent users |

## Scaling Triggers

| Metric | Current | Trigger | Action |
|---|---|---|---|
| CPU utilization | < 30% | > 70% | Scale backend to 2 replicas |
| DB connections | < 20 | > 80% of pool | Increase pool_size or add read replica |
| Redis memory | < 200MB | > 80% | Upgrade to cache.t3.small |
| API latency p95 | < 200ms | > 500ms | Scale horizontally |
| Users online | < 10 | > 100 | Add frontend replica |

## Growth Projections

### Phase 1: 100-1,000 Users
```yaml
Backend:  2 replicas, 1 CPU, 1GB each
PostgreSQL: db.t3.medium (2 vCPU, 4GB)
Redis:     cache.t3.small (1.5GB)
Frontend:  2 replicas, 0.5 CPU each
CDN:       CloudFront enabled
```

### Phase 2: 1,000-10,000 Users
```yaml
Backend:  5 replicas, 2 CPU, 2GB each (HPA)
PostgreSQL: db.t3.large + read replica
Redis:     cache.m5.large (cluster mode)
ClickHouse: For analytics queries
Frontend:  3 replicas, 1 CPU each
Celery:    3 workers
CDN:       Multi-region
```

### Phase 3: 10,000-100,000 Users
```yaml
Backend:  Microservices (20 services, independent scaling)
PostgreSQL: db.r5.xlarge + 2 read replicas
Redis:     cache.m5.xlarge (cluster)
ClickHouse: 3-node cluster
Kafka:     For event streaming
Frontend:  5+ replicas
Monitoring: Datadog/NewRelic
```

## Cost Estimates (AWS us-east-1)

| Phase | Monthly Cost (est.) | Per User |
|---|---|---|
| MVP (dev) | ~$50 | — |
| Phase 1 (100 users) | ~$200 | ~$2.00 |
| Phase 2 (5K users) | ~$800 | ~$0.16 |
| Phase 3 (50K users) | ~$3,500 | ~$0.07 |

## Load Testing Results (Targets)

| Scenario | Virtual Users | p95 Latency | Error Rate |
|---|---|---|---|
| Health check | 100 | < 10ms | 0% |
| Catalog queries | 50 | < 100ms | < 0.1% |
| Opportunities | 20 | < 500ms | < 0.5% |
| Login | 10/sec | < 200ms | 0% |

## Monitoring Thresholds

```yaml
Alerts:
  cpu_high:         > 80% for 5 min
  memory_high:      > 85% for 5 min
  disk_low:         < 20% free
  db_connections:   > 80% of max
  redis_memory:     > 80%
  error_rate:       > 1% for 5 min
  latency_p95:      > 2s for 5 min
```
