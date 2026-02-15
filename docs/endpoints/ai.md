# AI endpoints

AI/project-suggestion endpoints. On **api.akiflow.com**. Same auth as v5 (Bearer + akiflow-* headers).

## POST /ai/get-project/

- **Method**: POST
- **Path**: `/ai/get-project/`
- **Host**: `https://api.akiflow.com`
- **Purpose**: Get AI-suggested project (or method code) for a given title/context.

**Request**

- Headers: Standard API headers (Bearer, `akiflow-client-id`, `akiflow-platform`, `akiflow-version`, `origin`, `referer`, `content-type: application/json`).
- Body (JSON):
  - `title` (string): e.g. task or project title.
  - `links` (array): optional list (e.g. related links).
  - `connector_id` (string or null): optional.
  - `doc` (object or null): optional document/context.

**Response**

- Success: 200, JSON: `method` (number, e.g. 10 – likely an enum/code for suggested action or project type). Full shape TBD.
- Errors: 4xx on auth or validation failure.
