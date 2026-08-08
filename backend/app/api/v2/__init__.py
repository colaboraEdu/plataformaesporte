"""API v2 — Future version with breaking changes.

Planned improvements over v1:
- Unified response envelope: { data, meta, error }
- Cursor-based pagination for large datasets
- Bulk endpoints for batch operations
- WebSocket v2 with binary protocol
- Rate limit headers in all responses
- Idempotency keys for POST/PUT
- ETag support for caching
- Deprecation headers for sunset endpoints
"""

# v2 will be activated when breaking changes are needed.
# Current v1 endpoints remain stable and supported.
