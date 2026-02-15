# Calendars endpoints (v5)

All on **api.akiflow.com** (v5). Use `use_v5=True` in the client.

## GET /v5/calendars

- **Method**: GET
- **Path**: `/v5/calendars`
- **Host**: `https://api.akiflow.com`
- **Purpose**: List user's calendars (linked Google/Outlook/etc. and task calendar).

**Request**

- Headers: Standard API headers (Bearer, `akiflow-client-id`, `akiflow-platform`, `akiflow-version`, `origin`, `referer`).
- Query params:
  - `limit` (optional): max calendars to return (e.g. 2500).
  - `sync_token` (optional): opaque token for incremental sync (returned in previous response).
- Body: none

**Response**

- Success: 200, JSON:
  - `success` (bool), `message` (null or string)
  - `data`: array of calendar objects, each with:
    - `id`, `user_id`, `origin_id` (e.g. email), `connector_id` (e.g. "google")
    - `akiflow_account_id`, `origin_account_id`, `etag`
    - `title`, `description`, `content` (colorId, freeBusy, backgroundColor, foregroundColor)
    - `primary`, `akiflow_primary`, `read_only`
    - `url`, `color`, `icon`, `sync_status`
    - `settings` (visible, notificationsEnabled)
    - `timezone`, `fingerprints`, `global_updated_at`, `global_created_at`, `last_synced_at`
    - `hidden_at`, `clear_job_id`, `data`, `deleted_at`
  - `sync_token`: opaque string for next request (incremental sync)
  - `has_next_page`: boolean
- Errors: 401 if auth invalid/expired.

**Example**

```http
GET /v5/calendars?limit=2500 HTTP/1.1
Host: api.akiflow.com
accept: application/json
authorization: Bearer <token>
akiflow-client-id: 7a513f56-b4c4-4ab9-93aa-c19957985e56
akiflow-platform: mac
akiflow-version: 2.67.9
origin: https://web.akiflow.com
referer: https://web.akiflow.com/
```
