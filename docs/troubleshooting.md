# BetVision AI — Troubleshooting Guide

## Backend Issues

### API returns 500 errors
**Symptom**: All endpoints return `Internal Server Error`

**Checks**:
```bash
# 1. Database connectivity
docker exec betvision-pg pg_isready -U betvision
# → "accepting connections" = OK, else restart

# 2. Redis connectivity
docker exec betvision-rd redis-cli PING
# → "PONG" = OK, else restart

# 3. Check logs
tail -100 /tmp/betvision-server.log | grep ERROR
```

**Common causes**:
- Database connection pool exhausted → Increase `pool_size` in config
- Missing migration → Run `make db-migrate`
- Environment variable missing → Check `.env` file
- Port conflict → `fuser -k 8000/tcp`

### Slow responses (> 2 seconds)
```bash
# Check database slow queries
docker exec betvision-pg psql -U betvision -c "
  SELECT query, mean_exec_time, calls
  FROM pg_stat_statements
  ORDER BY mean_exec_time DESC LIMIT 5;"

# Check Redis cache hit rate
docker exec betvision-rd redis-cli INFO stats | grep keyspace_hits

# Clear stale cache
docker exec betvision-rd redis-cli FLUSHDB
```

### Opportunities endpoint returns 0 results
**Cause**: No matches with scheduled status in the database, or EV filter too restrictive.

**Fix**:
```bash
# Check match statuses
docker exec betvision-pg psql -U betvision -c "SELECT status, count(*) FROM match GROUP BY status;"

# Re-seed data if needed
make db-seed

# Relax EV filter in API call
curl "http://localhost:8000/api/v1/opportunities?min_ev=-100&limit=10"
```

### Authentication fails
| Symptom | Cause | Fix |
|---|---|---|
| `Invalid email or password` | Wrong credentials | Reset password or use `admin@betvision.ai / Admin@123` |
| `Token expired` | Access token > 30 min | Use refresh token endpoint |
| `Authentication required` | No Bearer header | Add `Authorization: Bearer TOKEN` |
| `403 Forbidden` | Insufficient role | Check user role in DB |

### Database migration fails
```bash
# Check current migration state
cd backend && alembic current

# Force to specific revision (careful!)
alembic downgrade -1  # Rollback last migration

# Manual fix
docker exec betvision-pg psql -U betvision -c "
  DELETE FROM alembic_version;
  INSERT INTO alembic_version VALUES ('<correct_revision>');"
```

## Frontend Issues

### White screen / blank page
```bash
# Check browser console (F12) for JavaScript errors
# Common: API connection refused → check backend is running
curl http://localhost:8000/health

# Clear Next.js cache
rm -rf frontend/.next && cd frontend && npm run dev
```

### Login redirects to /login repeatedly
**Cause**: Auth token expired or invalid.

**Fix**: Clear localStorage and re-login.
```javascript
// Browser console
localStorage.clear();
location.reload();
```

### Page shows loading skeleton forever
**Cause**: API request failing silently.

**Debug**:
1. Open browser DevTools → Network tab
2. Look for failed requests (red)
3. Check response for error details

### Dashboard shows "0 opportunities"
**Cause**: Backend not responding or database empty.

**Fix**:
```bash
make db-seed  # Repopulate with test data
curl http://localhost:8000/api/v1/opportunities?limit=3  # Verify
```

## Docker Issues

### Container won't start
```bash
# Check logs
docker logs betvision-backend

# Check port conflicts
ss -tlnp | grep -E '8000|3100|5433|6381'

# Reset everything
docker compose -f docker/docker-compose.yml down -v
docker compose -f docker/docker-compose.yml up -d
```

### Out of memory
```bash
# Check container resources
docker stats --no-stream

# Increase limits
docker update --memory 2g --memory-swap 3g betvision-backend
```

## Quick Fixes

```bash
# "Turn it off and on again"
make clean && make install && make db-reset && make dev

# Reset database completely
make db-reset

# Full restart
docker compose -f docker/docker-compose.yml restart
```
