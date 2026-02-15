# Accounts endpoints (v5)

Connector accounts (Google, Outlook, etc.) linked to the user. All on **api.akiflow.com** (v5).

## GET /v5/accounts

- **Method**: GET
- **Path**: `/v5/accounts`
- **Host**: `https://api.akiflow.com`
- **Purpose**: List linked accounts (e.g. Google, Outlook) that own calendars.

**Request**

- Headers: Standard API headers (Bearer, `akiflow-client-id`, `akiflow-platform`, `akiflow-version`, `origin`, `referer`).
- Query params:
  - `limit` (optional): max accounts to return (e.g. 2500).
  - `sync_token` (optional): opaque token for incremental sync (returned in previous response).
- Body: none

**Response**

- Success: 200, JSON:
  - `success` (bool), `message` (null or string)
  - `data`: array of account objects, each with:
    - `id`, `user_id`, `connector_id` (e.g. "google"), `account_id`, `origin_account_id`
    - `short_name`, `full_name`, `picture`, `identifier` (e.g. email)
    - `sync_status`, `status` (e.g. "INITIATED")
    - `details` (e.g. missingScopes, profile)
    - `data`, `autologin_token`
    - `global_created_at`, `global_updated_at`, `deleted_at`
  - `sync_token`: opaque string for next request (incremental sync)
  - `has_next_page`: boolean
- Errors: 401 if auth invalid/expired.

**Example**

```http
GET /v5/accounts?limit=2500 HTTP/1.1
Host: api.akiflow.com
accept: application/json
authorization: Bearer <token>
akiflow-client-id: 7a513f56-b4c4-4ab9-93aa-c19957985e56
akiflow-platform: mac
akiflow-version: 2.67.9
origin: https://web.akiflow.com
referer: https://web.akiflow.com/
```
