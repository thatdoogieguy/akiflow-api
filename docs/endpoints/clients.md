# Clients endpoints (v5)

Device/client registration (for sync, notifications). All on **api.akiflow.com** (v5).

## POST /v5/clients

- **Method**: POST
- **Path**: `/v5/clients`
- **Host**: `https://api.akiflow.com`
- **Purpose**: Register or upsert the current client (device/session) for the authenticated user.

**Request**

- Headers: Standard API headers (Bearer, `akiflow-client-id`, `akiflow-platform`, `akiflow-version`, `referer`, `content-type: application/json`).
- Body (JSON):
  - `id` (string): client id (same as `akiflow-client-id` header, e.g. `7a513f56-b4c4-4ab9-93aa-c19957985e56`).
  - `os` (string): e.g. `"Mac-web"`, `"Windows"`.
  - `release` (string): app version, e.g. `"2.67.9"`.
  - `os_version` (string): e.g. `"macOS 10.14.6"`.

**Response**

- Success: 200, JSON:
  - `success` (bool), `message` (null or string)
  - `data`: client object – `id`, `user_id`, `os`, `os_version`, `release`, `created_at`, `updated_at`, `notifications_token`, `notifications_revoked`, `device_id`, `ip_address`
- Errors: 401 if auth invalid/expired.
