# BetVision AI — Style Guide

## Python (Backend)

### Naming
```python
# ✅ Correct
class OpportunityEngine:
    def generate_opportunities(self, limit: int) -> list[Opportunity]:
        ...

# ❌ Wrong
class opportunityEngine:  # PascalCase
    def GenerateOpportunities(self):  # snake_case
```

### Imports
```python
# Standard library
import uuid
from datetime import datetime

# Third-party
from fastapi import APIRouter, Depends
from sqlalchemy import select

# Local
from app.core.database import get_db
from app.models.user import User
```

### Type Hints
```python
# Always use type hints
async def get_user(user_id: uuid.UUID) -> Optional[User]:
    ...

# Use Optional for nullable, Union for multiple types
from typing import Optional, Union
```

### Docstrings
```python
async def calculate_ev(probability: float, odd: float) -> ValueAnalysis:
    """Calculate Expected Value for a betting selection.

    Args:
        probability: Model estimated probability (0-1)
        odd: Best available decimal odd

    Returns:
        ValueAnalysis with EV %, risk score, and Kelly fraction
    """
```

## TypeScript (Frontend)

### Naming
```typescript
// ✅ Correct
interface OpportunityCardProps {
  opportunity: Opportunity;
  onClick?: () => void;
}

// ❌ Wrong
interface opportunityCardProps {  // PascalCase
  Opportunity: any;  // No `any`
}
```

### Components
```typescript
// Prefer function components with explicit return types
export function OpportunityCard({ opportunity, onClick }: OpportunityCardProps): JSX.Element {
  return <Card>...</Card>;
}
```

### State Management
```typescript
// Server state → React Query
const { data } = useQuery({ queryKey: ["opportunities"], queryFn: fetchOpps });

// Client state → Zustand
const { user, login } = useAuthStore();
```

### Styling
```typescript
// Tailwind with cn() utility
<div className={cn("base-class", isActive && "active-class")} />

// NEVER inline styles — use Tailwind classes
```

## Git Commits
```
feat: add opportunity card component
fix: correct EV calculation for negative odds
docs: update API reference for opportunities endpoint
test: add unit tests for Kelly criterion
refactor: extract odds normalization to service
chore: update dependencies
```

## API Design

### REST Endpoints
```
GET    /api/v1/catalog/matches        # List
GET    /api/v1/catalog/matches/{id}   # Detail
POST   /api/v1/auth/login             # Action
PUT    /api/v1/auth/me                # Update
DELETE /api/v1/strategies/{id}        # Delete
```

### Response Format
```json
{
  "data": { ... },
  "meta": { "total": 100, "page": 1 },
  "error": null
}
```

## Testing

### Unit Tests
```python
def test_positive_ev():
    """EV should be positive when model prob > implied prob."""
    result = calculate_ev(0.60, 2.00)
    assert result.expected_value_pct > 0
```

### Integration Tests
```python
async def test_opportunities_endpoint(client):
    response = await client.get("/api/v1/opportunities?limit=5")
    assert response.status_code == 200
    assert "opportunities" in response.json()
```

## Code Review Checklist
- [ ] Types are correct and complete
- [ ] Tests cover happy path and edge cases
- [ ] Error handling is present
- [ ] No hardcoded values (use config)
- [ ] Logging for debugging (not in production hot paths)
- [ ] Documentation updated
- [ ] No security vulnerabilities (OWASP Top 10)
