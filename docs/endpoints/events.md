# Events endpoints (v3)

Calendar events. On **api.akiflow.com**; uses **v3** path (not v5). Same auth as v5.

## GET /v3/events

- **Method**: GET
- **Path**: `/v3/events`
- **Host**: `https://api.akiflow.com`
- **Purpose**: List calendar events (with optional incremental sync by updatedAfter).

**Request**

- Headers: Standard API headers (Bearer, `akiflow-client-id`, `akiflow-platform`, `akiflow-version`, `referer`/origin). Note: API may accept `Akiflow-Platform` etc. (capitalized).
- Query params:
  - `per_page` (optional): max events per page (e.g. 2500).
  - `with_deleted` (optional): include deleted events (default false).
  - `updatedAfter` (optional): ISO 8601 datetime; return events updated after this time (incremental sync).
- Body: none

**Response**

- Success: 200, JSON:
  - `data`: array of event objects (shape TBD when non-empty)
  - `next_page_url`: null or URL string for next page (pagination)
- No `success`/`message`/`sync_token` (v3 shape differs from v5).

**Example**

```http
GET /v3/events?per_page=2500&with_deleted=false&updatedAfter=2026-02-13T06:43:35.703Z HTTP/1.1
Host: api.akiflow.com
Accept: application/json
Authorization: Bearer <token>
Akiflow-Client-Id: 7a513f56-b4c4-4ab9-93aa-c19957985e56
Akiflow-Platform: mac
Akiflow-Version: 2.67.9
Referer: https://web.akiflow.com/
```

---

## GET /v3/events/modifiers

- **Method**: GET
- **Path**: `/v3/events/modifiers`
- **Host**: `https://api.akiflow.com`
- **Purpose**: List event modifiers (e.g. recurrence overrides, exceptions).

**Request**

- Headers: Same as GET /v3/events.
- Query params: `per_page`, `with_deleted`, `updatedAfter` (same as /v3/events).
- Body: none

**Response**

- Success: 200, JSON: `data` (array), `next_page_url` (null or string). Same shape as /v3/events.
