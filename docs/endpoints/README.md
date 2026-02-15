# Endpoint documentation

Document each reverse-engineered endpoint here. One file per area (e.g. `tasks.md`, `calendar.md`) or one section per endpoint in a single file.

## Template per endpoint

```markdown
### [Action] – e.g. List tasks

- **Method**: GET | POST | PATCH | DELETE
- **Path**: `/v1/...` (full path after base URL)
- **Purpose**: One-line description.

**Request**

- Headers: _Required beyond auth (e.g. Content-Type)._
- Body (if any): _JSON shape or “none”._

**Response**

- Success: _e.g. 200, JSON shape._
- Errors: _e.g. 401, 403, 4xx._

**Example** (optional)

Request:
\`\`\`http
GET /api/tasks HTTP/1.1
Host: web.akiflow.com
\`\`\`

Response:
\`\`\`json
{ "tasks": [] }
\`\`\`
```

## Index (fill as you add endpoints)

| Area   | Action        | Method | Path (suffix) | File/Section |
|--------|---------------|--------|----------------|--------------|
| user   | get current   | GET    | /user/me (aki)           | user.md      |
| user   | get current v2| GET    | /api/v2/user (web)      | user.md      |
| user   | patch settings| PATCH  | /v5/user/settings (api)  | user.md      |
| chat   | get token     | POST   | /api/v1/chat/token (aki)     | chat.md      |
| chat   | query channel | POST   | Stream: /channels/messaging/:id/query | chat.md      |
| calendars | list        | GET    | /v5/calendars (api) | calendars.md |
| events    | list        | GET    | /v3/events (api)           | events.md    |
| events    | list modifiers | GET  | /v3/events/modifiers (api) | events.md    |
| clients   | register     | POST   | /v5/clients (api)   | clients.md   |
| ai        | get project  | POST   | /ai/get-project/ (api) | ai.md     |
| accounts  | list        | GET    | /v5/accounts (api)   | accounts.md  |
| time_slots| list        | GET    | /v5/time_slots (api) | time_slots.md|
| labels    | list        | GET    | /v5/labels (api)    | labels.md    |
| contacts  | list        | GET    | /v5/contacts (api)  | contacts.md  |
| tags      | list        | GET    | /v5/tags (api)      | tags.md      |
| tasks     | list        | GET    | /v5/tasks (api)     | tasks.md     |
| tasks     | patch       | PATCH  | /v5/tasks (api)     | tasks.md     |
| tasks  | create        | POST   | _/api/..._     | tasks.md     |
| …      | …             | …      | …              | …            |
