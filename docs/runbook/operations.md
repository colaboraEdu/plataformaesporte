# BetVision AI — Operations Runbook

## 1. System Architecture Overview

```
┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐
│  CDN     │──▶│  Nginx   │──▶│ Frontend │──▶│ Backend  │
│CloudFront│   │  :80/443 │   │  :3100   │   │  :8000   │
└──────────┘   └──────────┘   └──────────┘   └────┬─────┘
                                                   │
                          ┌────────────┬───────────┼───────────┬────────────┐
                          ▼            ▼           ▼           ▼            ▼
                    ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
                    │PostgreSQL│ │  Redis   │ │ ClickHse │ │ Celery   │ │OpenSearch│
                    │  :5433   │ │  :6381   │ │  :8123   │ │ Workers  │ │  :9200   │
                    └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘
```

## 2. Daily Operations

### 2.1 Health Check
```bash
# API health
curl http://localhost:8000/health

# System health dashboard
curl http://localhost:8000/api/v1/health-dashboard

# Database connectivity
docker exec betvision-pg pg_isready -U betvision

# Redis connectivity
docker exec betvision-rd redis-cli ping
```

### 2.2 Monitoring Dashboard
- **Prometheus**: http://localhost:8000/metrics
- **Grafana**: Import `docker/grafana-dashboard.json`
- **Alerts**: Configure AlertManager for:
  - Error rate > 1%
  - p95 latency > 2s
  - DB connections > 80%
  - Redis memory > 80%
  - Disk usage > 85%

### 2.3 Logs
```bash
# Backend logs
tail -f /tmp/betvision-server.log

# Docker logs
docker logs -f betvision-backend
docker logs -f betvision-postgres

# Structured logging (JSON)
grep ERROR /tmp/betvision-server.log | python -m json.tool
```

## 3. Incident Response

### 3.1 Severity Levels

| Level | Description | Response Time | Escalation |
|---|---|---|---|
| **P0** | Platform down, data loss | 5 min | All hands |
| **P1** | Major feature broken, payment issues | 15 min | On-call + TL |
| **P2** | Degraded performance, partial outage | 1 hour | On-call |
| **P3** | Minor bug, cosmetic issue | 24 hours | Next business day |

### 3.2 Incident Response Steps
1. **Acknowledge**: Respond to alert within SLA
2. **Triage**: Determine severity and impact
3. **Mitigate**: Stop the bleeding (rollback, scale up, circuit break)
4. **Resolve**: Fix root cause
5. **Post-mortem**: Document in `docs/postmortems/`

### 3.3 Common Incidents

**Database connection pool exhausted**
```bash
# Check connections
docker exec betvision-pg psql -U betvision -c "SELECT count(*) FROM pg_stat_activity;"
# Increase pool (if needed)
# Update DATABASE_URL with pool_size=50 in backend .env
# Restart backend
```

**High latency on opportunities endpoint**
```bash
# Check Redis cache hit rate
docker exec betvision-rd redis-cli INFO stats | grep keyspace
# Clear stale cache
docker exec betvision-rd redis-cli FLUSHDB
```

**Memory leak / OOM**
```bash
# Check container memory
docker stats betvision-backend
# Restart with increased memory limit
docker update --memory 2g betvision-backend
```

## 4. Backup & Restore

### 4.1 Automated Backup
```bash
# Daily backup via cron
0 3 * * * /home/suporte/plataforma-esporte/infra/scripts/backup-db.sh production
```

### 4.2 Manual Backup
```bash
make db-backup
```

### 4.3 Restore
```bash
# From latest backup
LATEST=$(ls -t /var/backups/betvision/*.sql.gz | head -1)
gunzip -c $LATEST | docker exec -i betvision-pg psql -U betvision -d betvision
```

## 5. Scaling

### 5.1 Vertical Scaling
```bash
# Increase resources
docker update --cpus 2 --memory 2g betvision-backend
```

### 5.2 Horizontal Scaling (Kubernetes)
```bash
kubectl scale deployment betvision-backend --replicas=5
# Or use HPA (auto-scaling)
kubectl apply -f infra/k8s/autoscaling.yaml
```

## 6. Maintenance Procedures

### 6.1 Database Migration
```bash
# Always backup first
make db-backup
# Run migrations
make db-migrate
# Verify
docker exec betvision-pg psql -U betvision -c "\dt"
```

### 6.2 Dependency Updates
```bash
# Backend
cd backend && .venv/bin/activate && pip list --outdated
# Frontend
cd frontend && npm outdated
# Update after testing
make install
```

### 6.3 SSL Certificate Renewal
```bash
# Let's Encrypt (if using cert-manager)
kubectl get certificates -A
# Manual renewal
certbot renew --dry-run
```

## 7. Emergency Contacts

| Role | Contact |
|---|---|
| **On-call Engineer** | PagerDuty escalation |
| **Tech Lead** | tech-lead@betvision.ai |
| **DevOps** | devops@betvision.ai |
| **Security** | security@betvision.ai |

## 8. Useful Queries

```sql
-- Active users today
SELECT count(DISTINCT user_id) FROM audit_log WHERE created_at > now() - interval '1 day';

-- Top opportunities by score
SELECT match_id, betvision_score, expected_value FROM opportunity ORDER BY betvision_score DESC LIMIT 10;

-- Database size
SELECT pg_size_pretty(pg_database_size('betvision'));

-- Slow queries (> 100ms)
SELECT query, mean_exec_time FROM pg_stat_statements ORDER BY mean_exec_time DESC LIMIT 10;
```
