# Akiflow API overview (reverse-engineered)

Captured from [web.akiflow.com](https://web.akiflow.com) Network tab.

## Base URLs

Akiflow uses **three** API hosts:

| Host | Use |
|------|-----|
| `https://aki.akiflow.com` | User profile (`/user/me`), chat (`/api/v1/chat/token`), etc. |
| `https://api.akiflow.com` | v5 API, e.g. user settings `PATCH /v5/user/settings` |
| `https://web.akiflow.com` | Web app + `/api/v2/*` (e.g. `GET /api/v2/user`). Same-origin; may require session cookies + `x-xsrf-token`. |

## Authentication

- **Bearer token (JWT)** – Used on all three hosts.
  - Header: `Authorization: Bearer <token>`
  - Copy from DevTools → Network → any API request. Token is short-lived; re-copy when it expires.
- **web.akiflow.com only** – Same-origin endpoints (e.g. `/api/v2/user`) also send:
  - **Cookies**: session, `akiflow_web_session`, `akiflow_web_token`, `XSRF-TOKEN`, etc. (optional for scripts if Bearer is enough).
  - **`x-xsrf-token`** header: value matches the `XSRF-TOKEN` cookie (URL-decode the cookie if needed). Set `AKIFLOW_XSRF_TOKEN` and optionally `AKIFLOW_COOKIE` when calling web host from a script.

## Required / common headers

The app sends these on API requests:

| Header | Example / note |
|--------|-----------------|
| `accept` | `application/json` |
| `authorization` | `Bearer <token>` |
| `akiflow-client-id` | `7a513f56-b4c4-4ab9-93aa-c19957985e56` (app client id) |
| `akiflow-platform` | `mac` (or `web`) |
| `akiflow-version` | `2.67.9` |
| `origin` | `https://web.akiflow.com` |
| `referer` | `https://web.akiflow.com/` |

Optional but often sent: `accept-language`, `content-type` for POST/PATCH.

## Rate limits / quirks

- CORS: requests are from `origin: https://web.akiflow.com` (same-site with API subdomain).
- Token expiry: JWT has an `exp` claim; refresh by re-copying from the web app or by capturing a token refresh flow if you find one.
