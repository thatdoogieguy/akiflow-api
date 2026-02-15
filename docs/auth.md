# Auth and tokens

See also: [Installation](installation.md) (first-time setup), [Configuration](configuration.md) (env vars).

## How auth works

- **Bearer token (JWT)** – Used for almost all API calls (aki.akiflow.com and api.akiflow.com).
- **Optional: cookies + XSRF** – Only needed for web.akiflow.com endpoints (e.g. `GET /api/v2/user`) if Bearer alone returns 401/403.

The Bearer token is a **short-lived JWT** (often ~30 minutes). There is no documented refresh API; the web app gets new tokens as part of its normal session.

## Getting a token

### Option A: Login script (browser → .env)

A small script opens a browser (Chrome user agent), navigates to Akiflow, and writes the Bearer token to `.env` as soon as you log in and the app makes an API call.

```bash
pip install playwright
playwright install chromium
python scripts/login_and_save_token.py
```

Then log in in the opened window (email → magic link → code). Once the app loads and sends any request to aki/api, the script captures the token and updates `.env`. You can close the browser or wait for the script to exit.

### Option B: Manual copy from DevTools

1. Log in at [web.akiflow.com](https://web.akiflow.com).
2. Open DevTools (F12) → **Network** → filter **Fetch/XHR**.
3. Trigger any API request (e.g. open a list or your profile).
4. Click a request to **aki.akiflow.com** or **api.akiflow.com**.
5. In **Request Headers**, find `authorization: Bearer eyJ...`.
6. Copy the value after `Bearer ` (the whole JWT string).
7. Put it in `.env` as `AKIFLOW_TOKEN=eyJ...`.

## When the token expires

- You’ll get **401 Unauthorized** from the API.
- Option 1: **Manual refresh** – Repeat “Getting a token” above and update `AKIFLOW_TOKEN` in `.env`.
- Option 2: **Check before calling** – Use the client’s `get_token_expiry_utc()` or `is_token_expired()` (see below) and re-prompt or re-copy the token when expired or soon-to-expire.

## Getting new tokens automatically

We have **not** reverse-engineered a token refresh endpoint. The app may:

- Use a **refresh token** or **session endpoint** that returns a new JWT (e.g. under web.akiflow.com or aki.akiflow.com). If you find one in Network (e.g. “refresh”, “token”, “session”), capture it and we can add a `refresh_token()` helper.
- Rely on **session cookies** and issue a new Bearer when the web app loads. In that case, long-lived scripts need to either re-use a short-lived token (manual refresh) or implement a small browser/session flow to obtain a new token.

For now, **treat the token as short-lived and refresh manually** (or run scripts within one session and refresh when you get 401).

### What we searched (without your browser)

We fetched the **login page** JS bundle (`https://web.akiflow.com/build/assets/index-cdfffb43.js`) and searched for token/refresh logic. Found:

- The API client sets `Authorization: Bearer ${accessToken}` from a config object (`t.accessToken`).
- Routes reference `/user/me`, `/auth/social/*`, and OAuth – but **no dedicated “refresh token” URL** in that bundle.
- The **logged-in app** (loaded at `web.akiflow.com/` or `/app/stable/...`) uses **different JS chunks** (e.g. `621.chunk.js`). Those are only loaded after login, so we can’t fetch them without your session. Any refresh or “get new access token” logic is likely in those chunks.

To find it in your browser: log in, open DevTools → Network → reload, filter by “token” or “auth” or “refresh”, and see which request returns a new Bearer (or look in Sources for the app’s JS and search for “accessToken” or “refresh”).

### HAR (web.akiflow.com) findings

From a captured HAR of the magic-link login flow:

- **POST** `https://web.akiflow.com/auth/email/<email>?expires=...&signature=...`  
  Body: `{"email":"...","code":"<6-digit>"}`.  
  Response: **200**, `Content-Type: application/json`, body size **102 bytes** — but the response body was **not saved** in the HAR (no `content.text`), so we don’t see the exact JSON. That response is almost certainly where the app receives the **Bearer JWT** (e.g. `{"token":"eyJ..."}` or `{"access_token":"eyJ..."}`).
- The same JWT appears later in the HAR in:
  - **Authorization** header on requests to aki.akiflow.com / api.akiflow.com
  - **GET** `https://aki.akiflow.com/api/v1/chat/token` response: `{"token":"<same JWT>","channel":{"id":"..."}}` (chat endpoint returns the same token for Stream.io)
  - Stream.io WebSocket connect URL: `authorization=<same JWT>`
- No separate “refresh” or “session” request was found in the HAR; the token in the capture is the one issued from the auth/email step and then reused.

So: the **only place** that issues the Bearer token in this flow is the POST auth/email response. For scripts, that means either (1) obtain the token once from that response (e.g. by capturing the response body when logging in) or (2) keep using the token until 401 and then get a new one manually from the browser.

## Optional: web.akiflow.com cookies + XSRF

For endpoints on **web.akiflow.com** (e.g. `get_user_v2()`):

- If you get 401/403 with only the Bearer, the app may require **session cookies** and **x-xsrf-token**.
- In DevTools → **Application** → **Cookies** → `https://web.akiflow.com`, copy:
  - **XSRF-TOKEN** → set as `AKIFLOW_XSRF_TOKEN` in `.env` (use the decoded value if it’s URL-encoded).
  - Optionally, the full **Cookie** header string → set as `AKIFLOW_COOKIE` in `.env`.

These cookies are session cookies and will expire when the browser session ends; then repeat the copy from the browser after logging in again.
