# BetVision AI — Performance Tuning Guide

## Backend Performance

### Database Optimization

```sql
-- Essential indexes (auto-created via SQLAlchemy, verify)
CREATE INDEX IF NOT EXISTS idx_odds_match_captured ON odds_snapshot(match_id, captured_at DESC);
CREATE INDEX IF NOT EXISTS idx_match_status_kickoff ON match(status, kickoff_time);
CREATE INDEX IF NOT EXISTS idx_opportunity_score ON opportunity(betvision_score DESC);
CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_log(created_at DESC);

-- Analyze query performance
EXPLAIN ANALYZE SELECT * FROM odds_snapshot WHERE match_id = '...' ORDER BY captured_at DESC LIMIT 10;
```

### Connection Pool Tuning
```python
# backend/app/core/database.py
engine = create_async_engine(
    settings.DATABASE_URL,
    pool_size=20,        # Base connections
    max_overflow=10,     # Extra under load
    pool_pre_ping=True,  # Validate before use
    pool_recycle=3600,   # Recycle hourly
)
```

### Redis Caching Strategy
```python
# Cache frequently-accessed data
# Countries: 1 hour (rarely changes)
# Competitions: 30 minutes
# Today's matches: 5 minutes
# Live matches: 30 seconds
# Opportunities: 2 minutes
```

### Async Processing
- **Opportunity generation**: Move to Celery for > 50 matches
- **Backtesting**: Always async (Celery)
- **Email sending**: Always async (Celery)
- **PDF generation**: Async for large reports

## Frontend Performance

### Next.js Optimization
```javascript
// next.config.js
const nextConfig = {
  images: { formats: ['image/avif', 'image/webp'] },
  experimental: { optimizeCss: true },
  compiler: { removeConsole: process.env.NODE_ENV === 'production' },
};
```

### Bundle Size Optimization
```bash
# Analyze bundle
cd frontend && npx next build && npx @next/bundle-analyzer

# Lazy load heavy components
const HeavyChart = dynamic(() => import('@/components/charts/HeavyChart'), {
  loading: () => <Skeleton className="h-64" />,
  ssr: false,
});
```

### Caching Strategy
| Route | Cache TTL | Reason |
|---|---|---|
| `/` (landing) | 1 hour | Static content |
| `/planos` | 1 day | Rarely changes |
| `/dashboard` | No cache | Dynamic per user |
| `/oportunidades` | 2 min | Frequent updates |
| `/jogos` | 5 min | Moderate updates |

## Infrastructure

### Kubernetes Resource Limits
```yaml
resources:
  requests:
    cpu: 250m
    memory: 512Mi
  limits:
    cpu: 1000m
    memory: 1Gi
```

### Horizontal Pod Autoscaler
```yaml
minReplicas: 2
maxReplicas: 20
metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        averageUtilization: 70
```

### CDN Configuration
- Static assets: 30 days cache
- API responses: 1-5 min cache
- Images: 1 year cache (with hash in URL)

## Benchmarks (Targets)

| Endpoint | p50 | p95 | p99 |
|---|---|---|---|
| `/health` | < 5ms | < 10ms | < 20ms |
| `/api/v1/catalog/countries` | < 20ms | < 50ms | < 100ms |
| `/api/v1/catalog/matches` | < 50ms | < 150ms | < 300ms |
| `/api/v1/opportunities` | < 200ms | < 500ms | < 1000ms |
| `/api/v1/opportunities/dashboard` | < 100ms | < 300ms | < 500ms |
