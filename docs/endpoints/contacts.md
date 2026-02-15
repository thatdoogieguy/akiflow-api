# Contacts endpoints (v5)

Contacts (e.g. for Meet With / scheduling). All on **api.akiflow.com** (v5).

## GET /v5/contacts

- **Method**: GET
- **Path**: `/v5/contacts`
- **Host**: `https://api.akiflow.com`
- **Purpose**: List user's contacts.

**Request**

- Headers: Standard API headers (Bearer, `akiflow-client-id`, `akiflow-platform`, `akiflow-version`, `origin`, `referer`).
- Query params:
  - `limit` (optional): max items to return (e.g. 2500).
  - `sync_token` (optional): opaque token for incremental sync (returned in previous response).
- Body: none

**Response**

- Success: 200, JSON:
  - `success` (bool), `message` (null or string)
  - `data`: array of contact objects (shape TBD when non-empty)
  - `sync_token`: opaque string for next request (incremental sync)
  - `has_next_page`: boolean
- Errors: 401 if auth invalid/expired.
