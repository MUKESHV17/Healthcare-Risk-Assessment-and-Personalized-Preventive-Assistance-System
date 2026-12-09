# API Reference

> Status: Phase 1 Skeleton — endpoints will be documented here as each phase adds routes.

## Base URL
- Local development: `http://localhost:8000`

## Health Check

### `GET /health`
Returns service health status and the mandatory screening disclaimer.

**Response `200 OK`:**
```json
{
  "status": "ok",
  "app": "MedRisk AI",
  "environment": "development",
  "version": "0.1.0",
  "disclaimer": "This is a screening aid, not a diagnosis."
}
```
