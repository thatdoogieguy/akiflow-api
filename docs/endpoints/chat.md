# Chat endpoints

## POST /api/v1/chat/token

- **Method**: POST
- **Path**: `/api/v1/chat/token`
- **Purpose**: Obtain a token for the chat / Aki feature (e.g. for real-time or AI chat).

**Request**

- Headers: Standard API headers (Bearer token, `akiflow-client-id`, `akiflow-platform`, `akiflow-version`, `origin`, `referer`).
- Body: none (`content-length: 0`).

**Response**

- Success: 200, JSON:
  - `token` (string): JWT for the chat channel (short-lived; has `user_id`, `exp`).
  - `channel`: `{ "id": "<uuid>" }` – channel id for the chat session.
- Errors: 401 if auth invalid/expired.

**Example**

```http
POST /api/v1/chat/token HTTP/1.1
Host: aki.akiflow.com
accept: application/json
authorization: Bearer <token>
akiflow-client-id: 7a513f56-b4c4-4ab9-93aa-c19957985e56
akiflow-platform: mac
akiflow-version: 2.67.9
origin: https://web.akiflow.com
referer: https://web.akiflow.com/
```

---

## Stream.io channel query (Aki chat backend)

Akiflow uses **Stream Chat** (chat.stream-io-api.com) for the Aki chat. Use the **token** and **channel.id** from `POST /api/v1/chat/token` to call Stream.

- **Method**: POST
- **Path**: `/channels/messaging/{channel_id}/query`
- **Host**: `https://chat.stream-io-api.com`
- **Purpose**: Query/watch the Aki chat channel (messages, state).

**Query params**

- `user_id` – Akiflow user id (e.g. from `get_me()` or JWT payload).
- `connection_id` – Optional UUID (e.g. for reconnection).
- `api_key` – Stream app API key (Akiflow app uses `2avyy6etvgah`; may be overridable via env).

**Request**

- Headers:
  - `authorization`: **Chat JWT** from `get_chat_token()` (not the main Akiflow Bearer).
  - `stream-auth-type`: `jwt`
  - `content-type`: `application/json`
  - `origin`, `referer`: `https://web.akiflow.com`
  - Optional: `x-stream-client`, `x-client-request-id`
- Body (JSON): `{"data":{},"state":true,"watch":true,"presence":false}` – Stream channel query payload.

**Response**

- Success: 200, JSON:
  - `channel` – id, type, cid, last_message_at, created_at, updated_at, created_by (e.g. aki-87), config (typing_events, read_events, message_retention, etc.), own_capabilities, member_count
  - `messages` – array of message objects: id, text, html, type, user, attachments, created_at, updated_at, cid, etc. (Aki welcome message and history)
  - `pinned_messages` – array
  - `watcher_count` – number
  - `read` – array of { user, last_read, unread_messages, last_read_message_id } per member
  - `members` – array of { user_id, user, status, role, channel_role, ... }
  - `membership` – current user’s membership (user, status, role, channel_role)
  - `threads` – array (reply threads)
  - `duration` – e.g. "12.41ms"
- Errors: 4xx if token invalid or channel/user mismatch.

**Example**

```http
POST /channels/messaging/37dacabe-a65b-422f-b057-77fea1d10684/query?user_id=214987&api_key=2avyy6etvgah HTTP/1.1
Host: chat.stream-io-api.com
authorization: <chat_jwt_from_get_chat_token>
stream-auth-type: jwt
content-type: application/json
origin: https://web.akiflow.com
referer: https://web.akiflow.com/
```
