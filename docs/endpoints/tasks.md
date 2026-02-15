# Tasks endpoints (v5)

All on **api.akiflow.com** (v5). Use `use_v5=True` in the client.

## GET /v5/tasks

- **Method**: GET
- **Path**: `/v5/tasks`
- **Host**: `https://api.akiflow.com`
- **Purpose**: List user's tasks.

**Request**

- Headers: Standard API headers (Bearer, `akiflow-client-id`, `akiflow-platform`, `akiflow-version`, `origin`, `referer`).
- Query params:
  - `limit` (optional): max tasks to return (e.g. 2500).
  - `sync_token` (optional): opaque token for incremental sync (returned in previous response).
- Body: none

**Response**

- Success: 200, JSON:
  - `success` (bool), `message` (null or string)
  - `data`: array of task objects, each with:
    - `id`, `user_id`, `recurring_id`, `title`, `description`
    - `date`, `datetime`, `datetime_tz`, `original_date`, `original_datetime`
    - `duration`, `recurrence`, `recurrence_version`, `status`, `priority`, `dailyGoal`
    - `done`, `done_at`, `read_at`, `listId`, `section_id`, `tags_ids`
    - `sorting`, `sorting_label`, `origin`, `due_date`
    - `connector_id`, `origin_id`, `origin_account_id`, `akiflow_account_id`
    - `doc`, `calendar_id`, `time_slot_id`, `links`, `content`, `data`
    - `trashed_at` (set to ISO 8601 datetime to move task to trash), `plan_unit`, `plan_period`
    - `global_list_id_updated_at`, `global_tags_ids_updated_at`, `global_created_at`, `global_updated_at`, `deleted_at`
  - `sync_token`: opaque string for next request (incremental sync)
  - `has_next_page`: boolean
- Errors: 401 if auth invalid/expired.

**Example**

```http
GET /v5/tasks?limit=2500 HTTP/1.1
Host: api.akiflow.com
accept: application/json
authorization: Bearer <token>
akiflow-client-id: 7a513f56-b4c4-4ab9-93aa-c19957985e56
akiflow-platform: mac
akiflow-version: 2.67.9
origin: https://web.akiflow.com
referer: https://web.akiflow.com/
```

---

## PATCH /v5/tasks

- **Method**: PATCH
- **Path**: `/v5/tasks`
- **Host**: `https://api.akiflow.com`
- **Purpose**: **Create or update** tasks. Send an array of task objects. Same endpoint for both: use a **new uuid** for `id` to create, or an existing task’s `id` to update.

**Request**

- Headers: Standard API headers + `content-type: application/json`.
- Body: **JSON array** of task objects. Each object can include (among others):
  - `id` (string): task uuid. Use a **new uuid for create**, or existing id for update.
  - `title`, `description` (can be HTML), `status`, `date`, `datetime` (ISO 8601 for scheduled time), `datetime_tz`, `duration` (seconds, e.g. 900 = 15 min), `done`, `done_at`
  - `sorting`, `sorting_label`, `listId` (list uuid to assign task to), `section_id`, `tags_ids`, `links`
  - `due_date`, `calendar_id`, `time_slot_id`, `plan_unit`, `plan_period`
  - `recurring_id`, `recurrence`, `recurrence_version`, `original_date`, `original_datetime`
  - `connector_id`, `origin_id`, `origin_account_id`, `origin`, `doc`, `content`, `data`
  - `trashed_at`, `global_created_at`, `global_updated_at`, `deleted_at`

**Response**

- Success: 200, JSON:
  - `success` (bool), `message` (e.g. "1 entities processed successfully, 0 failed")
  - `data`: array of task objects as stored (id, user_id, title, date, datetime, status, done, listId, tags_ids, sorting, links, calendar_id, time_slot_id, global_created_at, global_updated_at, etc.)
  - `failed`: array of failed items (if any)
- Errors: 401 if auth invalid/expired.
