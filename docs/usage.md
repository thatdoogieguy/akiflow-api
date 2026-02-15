# Usage

You can use the Akiflow API from **Python**, the **command-line (CLI)**, or an **HTTP server**. All three use the same credentials from your `.env` file (see [Configuration](configuration.md) and [Auth](auth.md)).

---

## 1. Python API

Use the package in your own scripts, notebooks, or applications.

### Basic import

```python
from akiflow_api import create_task, list_tasks, patch_tasks
```

### Create a task

```python
# Minimal: title only (uses default date and timezone)
create_task("Buy milk")

# With list (project), date, duration, description
create_task(
    "Team standup",
    listId="your-list-uuid-here",
    date="2025-03-01",
    duration=900,           # seconds (15 min)
    description="Daily 15min sync",
)
# Optional: datetime (ISO 8601), datetime_tz, tags_ids, section_id, due_date, calendar_id, etc.
```

`create_task(title, **kwargs)` returns the same shape as the API: `{ "success", "message", "data", "failed" }`. The new task is in `data[0]`.

### List tasks

```python
resp = list_tasks(limit=100)
tasks = resp.get("data") or []
for t in tasks:
    print(t["id"], t["title"], t.get("date"))
```

Optional: `sync_token=resp.get("sync_token")` for incremental sync on the next call.

### Update tasks

```python
from akiflow_api import patch_tasks

# Update one task (partial payload; include id)
patch_tasks([{
    "id": "existing-task-uuid",
    "title": "New title",
    "done": True,
    "done_at": "2025-03-01T12:00:00.000Z",
})
```

### Other functions

| Function | Purpose |
|----------|---------|
| `get_me()` | Current user profile (aki.akiflow.com) |
| `list_calendars()` | List calendars |
| `list_labels()` | List labels |
| `list_tags()` | List tags |
| `list_accounts()` | List linked accounts (connectors) |
| `is_token_expired(buffer_seconds=60)` | `True` if token missing or expired (within buffer) |
| `get_token_expiry_utc()` | Token expiry as Unix timestamp, or `None` |
| `require_token()` | Raises `ValueError` if no token or expired (use before batch scripts) |

More endpoints (user settings, chat, events, etc.) are in `akiflow_api.client`; see [API overview](api-overview.md) and [Endpoints](endpoints/README.md).

### Example: script that creates a task and lists recent ones

```python
from akiflow_api import create_task, list_tasks, require_token

require_token()
create_task("Reminder from my script", date="2025-03-15")
resp = list_tasks(limit=5)
for t in resp.get("data") or []:
    print(t["title"])
```

---

## 2. CLI (akiflow)

The **`akiflow`** command is available after `pip install -e .`. It loads `.env` from the current directory or the package/project root.

### Task: create

Create a single task.

```bash
akiflow task create "Title"
akiflow task create "Meeting" --list-id UUID --date 2025-03-01 --duration 1800
akiflow task create "Note" --description "Some notes" --json
```

| Option | Description |
|--------|-------------|
| `title` | (positional) Task title |
| `--list-id UUID` | List (project) ID |
| `--date YYYY-MM-DD` | Date |
| `--datetime ISO8601` | Scheduled datetime |
| `--datetime-tz TZ` | Timezone (default: Australia/Melbourne) |
| `--description TEXT` | Description |
| `--duration N` | Duration in seconds (e.g. 900 = 15 min) |
| `--tags-ids ID [ID ...]` | Tag UUIDs |
| `--json` | Print full API response as JSON |

### Task: list

List tasks.

```bash
akiflow task list
akiflow task list --limit 200 --json
```

| Option | Description |
|--------|-------------|
| `--limit N` | Max tasks (default 100) |
| `--json` | Print raw API response as JSON |

### Task: update

Update one task by ID.

```bash
akiflow task update TASK_UUID --title "New title"
akiflow task update TASK_UUID --done
akiflow task update TASK_UUID --list-id NEW_LIST_UUID --duration 3600 --json
```

| Option | Description |
|--------|-------------|
| `task_id` | (positional) Task UUID |
| `--title TITLE` | New title |
| `--description TEXT` | New description |
| `--date YYYY-MM-DD` | New date |
| `--datetime ISO8601` | New scheduled datetime |
| `--duration N` | Duration in seconds |
| `--list-id UUID` | Move to list |
| `--done` | Mark as done |
| `--json` | Print full API response as JSON |

### Serve (HTTP server)

Run the HTTP API for webhooks or external callers.

```bash
akiflow serve
akiflow serve --port 8765 --host 0.0.0.0
akiflow serve --api-key my-secret-key
```

| Option | Description |
|--------|-------------|
| `--host HOST` | Bind host (default: 127.0.0.1) |
| `--port PORT` | Port (default: 8765) |
| `--api-key KEY` | Require `X-API-Key: KEY` on each request (recommended if exposed) |

Requires: `pip install "akiflow-api[server]"`. See [HTTP server](#3-http-server) below.

---

## 3. HTTP server

Run a small HTTP API that creates and updates tasks using your `.env` credentials. Useful for webhooks, Zapier, n8n, IFTTT, or any tool that can send HTTP requests.

### Start the server

```bash
pip install "akiflow-api[server]"
akiflow serve --port 8765
# Optional: require an API key when exposing beyond localhost
akiflow serve --port 8765 --api-key your-secret-key
```

The server reads `AKIFLOW_TOKEN` (and optional `AKIFLOW_*` vars) from `.env` in the current or project directory.

### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check; returns `{"status": "ok"}` |
| GET | `/tasks` | List tasks. Query: `limit` (default 100) |
| POST | `/tasks` | Create a task. Body: see below |
| PATCH | `/tasks` | Update a task. Body: see below |

If you started the server with `--api-key KEY`, send the header on every request:

```http
X-API-Key: your-secret-key
```

### POST /tasks — create task

**Request body (JSON):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `title` | string | Yes | Task title |
| `list_id` or `listId` | string | No | List (project) UUID |
| `date` | string | No | YYYY-MM-DD |
| `datetime` | string | No | ISO 8601 datetime |
| `datetime_tz` | string | No | Timezone (e.g. Australia/Melbourne) |
| `description` | string | No | Description |
| `duration` | number | No | Duration in seconds |
| `tags_ids` | array of strings | No | Tag UUIDs |

**Example:**

```bash
curl -X POST http://127.0.0.1:8765/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "From webhook", "date": "2025-03-01", "duration": 1800}'
```

With API key:

```bash
curl -X POST http://127.0.0.1:8765/tasks \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-secret-key" \
  -d '{"title": "From webhook"}'
```

**Response:** Same as the Akiflow API (e.g. `success`, `message`, `data` with the created task). On auth error: 401 with message.

### PATCH /tasks — update task

**Request body (JSON):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | Yes | Task UUID |
| `title` | string | No | New title |
| `description` | string | No | New description |
| `date` | string | No | YYYY-MM-DD |
| `datetime` | string | No | ISO 8601 |
| `duration` | number | No | Seconds |
| `listId` | string | No | Move to list |
| `done` | boolean | No | Mark done |
| `done_at` | string | No | ISO 8601 (e.g. when done) |

**Example:**

```bash
curl -X PATCH http://127.0.0.1:8765/tasks \
  -H "Content-Type: application/json" \
  -d '{"id": "task-uuid-here", "title": "Updated title", "done": true}'
```

### GET /tasks — list tasks

**Query parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `limit` | integer | 100 | Max tasks to return |

**Example:**

```bash
curl "http://127.0.0.1:8765/tasks?limit=20"
```

---

## Summary

- **Python:** `from akiflow_api import create_task, list_tasks, patch_tasks` and call with your own logic.
- **CLI:** `akiflow task create/list/update` for scripts, cron, Alfred, Raycast.
- **HTTP:** `akiflow serve` and then `GET/POST/PATCH /tasks` from any client; use `--api-key` when exposing the server.

For env vars and options: [Configuration](configuration.md). For auth and tokens: [Auth and tokens](auth.md).
