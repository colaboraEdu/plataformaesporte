# BetVision AI — Disaster Recovery Plan

## Recovery Objectives

| Metric | Target |
|---|---|
| **RTO** (Recovery Time Objective) | < 4 hours |
| **RPO** (Recovery Point Objective) | < 1 hour (data loss) |
| **Max Tolerable Downtime** | 8 hours |

## Disaster Scenarios & Response

### Scenario 1: Database Failure

**Symptoms**: 5xx errors on all endpoints, health check fails

**Response**:
```bash
# 1. Verify failure
curl http://localhost:8000/health
docker logs betvision-postgres

# 2. Attempt restart
docker restart betvision-postgres

# 3. If restart fails, restore from backup
LATEST_BACKUP=$(aws s3 ls s3://betvision-backups/production/ --recursive | sort | tail -1 | awk '{print $4}')
aws s3 cp s3://betvision-backups/$LATEST_BACKUP /tmp/restore.sql.gz
gunzip -c /tmp/restore.sql.gz | docker exec -i betvision-pg psql -U betvision -d betvision

# 4. Verify recovery
make db-migrate
curl http://localhost:8000/health
```

### Scenario 2: Region Outage (AWS us-east-1)

**Response**:
```bash
# 1. Deploy to secondary region (us-west-2)
cd infra/terraform
terraform workspace select us-west-2
terraform apply -var="aws_region=us-west-2"

# 2. Update DNS
# Route 53 failover to us-west-2 endpoint

# 3. Restore database from cross-region backup
```

### Scenario 3: Security Breach

**Response**:
1. **Isolate**: Revoke all API keys, rotate secrets
```bash
# Rotate JWT secret
kubectl delete secret betvision-secrets
kubectl create secret generic betvision-secrets --from-literal=secret-key=$(openssl rand -hex 32)
```

2. **Audit**: Check audit logs for unauthorized access
```sql
SELECT * FROM audit_log WHERE created_at > now() - interval '24 hours' ORDER BY created_at DESC;
```

3. **Notify**: Email security@betvision.ai, notify affected users within 72h (LGPD)

### Scenario 4: DDoS Attack

**Response**:
```bash
# 1. Enable AWS Shield Advanced (auto-enabled on CloudFront)
# 2. Increase rate limiting
# Update RateLimitMiddleware with lower limits
# 3. Block malicious IPs via WAF
```

## Backup Strategy

| Data | Frequency | Retention | Location |
|---|---|---|---|
| PostgreSQL | Daily | 30 days | S3 (cross-region) |
| Redis | Every 6h | 7 days | S3 |
| Config (Terraform state) | Per apply | Indefinite | S3 (versioned) |
| Container images | Per build | 90 days | ECR |

## Testing

- **Quarterly**: Full DR simulation (restore from backup, deploy to secondary region)
- **Monthly**: Backup restore test on staging
- **Per deploy**: Health check automation

## Communication Plan

| Audience | Channel | Timing |
|---|---|---|
| Internal team | Slack #incidents | Immediately |
| Customers | Status page (http://localhost:3100/status) | < 15 min |
| Enterprise clients | Email | < 30 min |
| Public | Twitter/X @betvision_ai | < 1 hour |
