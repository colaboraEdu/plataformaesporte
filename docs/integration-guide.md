# BetVision AI — Integration Guide

## Quick Start

### 1. Get API Access
```bash
# Create account
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"dev@company.com","username":"dev","password":"Secure@123","full_name":"Developer","accepted_terms":true}'

# Get token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"dev@company.com","password":"Secure@123"}'
```

### 2. API Key (for server-to-server)
```bash
# Create API key
curl -X POST "http://localhost:8000/api/v1/api-keys?name=production" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Use API key
curl "http://localhost:8000/api/v1/opportunities?limit=5" \
  -H "Authorization: Bearer bv_YOUR_API_KEY"
```

## Python SDK

```python
from betvision import BetVisionClient

client = BetVisionClient(api_key="bv_your_key")

# Get opportunities
opps = client.opportunities.list(limit=10, min_ev=5)
for o in opps["opportunities"]:
    print(f"#{o['rank']} {o['home_team']} vs {o['away_team']} — Score {o['betvision_score']}")

# Get today's matches
matches = client.matches.today()

# Chat with Hermes Agent
answer = client.hermes.chat("Best opportunities today?")
```

## REST API Examples

### Opportunities with Filters
```bash
# Premium opportunities (EV > 5%, confidence > 70%)
curl "http://localhost:8000/api/v1/opportunities?min_ev=5&min_probability=0.7&sort_by=score&limit=10" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Match Detail with Odds Comparison
```bash
# Get match
MATCH_ID=$(curl -s "http://localhost:8000/api/v1/catalog/matches?page_size=1" | jq -r '.items[0].id')

# Odds comparison
curl "http://localhost:8000/api/v1/premium/odds-comparison/$MATCH_ID" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Monte Carlo Simulation
```bash
curl -X POST "http://localhost:8000/api/v1/premium/monte-carlo/$MATCH_ID?simulations=50000" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## GraphQL

```graphql
query {
  matches(limit: 5, status: "scheduled") {
    homeTeam { name }
    awayTeam { name }
    kickoffTime
  }
  opportunities(limit: 5) {
    score
    homeTeam
    awayTeam
    selection
    expectedValuePct
  }
}
```

## WebSocket (Real-time)

```javascript
const ws = new WebSocket("ws://localhost:8000/ws/live");
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (data.type === "live_update") {
    console.log("Live matches:", data.matches);
  }
};
```

## Webhooks

```bash
# Register webhook
curl -X POST "http://localhost:8000/api/v1/advanced/webhooks?url=https://your-server.com/webhook&events=opportunity.new" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Rate Limits

| Tier | Requests/min | Burst |
|---|---|---|
| Free | 60 | 10 |
| Premium | 300 | 50 |
| Enterprise | 1000 | 200 |
| API Key | 500 | 100 |

## Support

- **API Docs**: http://localhost:8000/docs
- **GraphQL Playground**: http://localhost:8000/graphql
- **Status Page**: http://localhost:3100/status
- **Email**: api-support@betvision.ai
