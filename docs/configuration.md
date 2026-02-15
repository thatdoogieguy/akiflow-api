# Configuration

Configuration is done via **environment variables**, typically in a `.env` file in the project root (or current working directory). The CLI and HTTP server load `.env` automatically when present.

## Environment variables

### Required

| Variable | Description |
|----------|-------------|
| `AKIFLOW_TOKEN` | Bearer JWT for API requests. Copy from DevTools or use the [login script](auth.md#option-a-login-script-browser--env). Short-lived (~30 min); re-copy or re-run the script when you get 401. |

### Optional — API endpoints

| Variable | Default | Description |
|----------|---------|-------------|
| `AKIFLOW_BASE_URL` | `https://aki.akiflow.com` | Base URL for aki (user/me, chat token). |
| `AKIFLOW_BASE_URL_V5` | `https://api.akiflow.com` | Base URL for v5 API (tasks, calendars, labels, etc.). |
| `AKIFLOW_BASE_URL_WEB` | `https://web.akiflow.com` | Base URL for web app API (e.g. `/api/v2/user`). |

### Optional — Headers

| Variable | Default | Description |
|----------|---------|-------------|
| `AKIFLOW_PLATFORM` | `mac` | Sent as `akiflow-platform` header (e.g. `web`, `mac`). |
| `AKIFLOW_VERSION` | `2.67.9` | Sent as `akiflow-version` header. |

### Optional — Web host (web.akiflow.com only)

Only needed if you call endpoints on **web.akiflow.com** (e.g. `get_user_v2()`) and get 401/403 with Bearer alone.

| Variable | Description |
|----------|-------------|
| `AKIFLOW_XSRF_TOKEN` | Value of the `XSRF-TOKEN` cookie (URL-decoded). Sent as `x-xsrf-token` header. |
| `AKIFLOW_COOKIE` | Full `Cookie` header string (e.g. `akiflow_web_session=...; XSRF-TOKEN=...`). |

See [Auth and tokens](auth.md#optional-webakiflowcom-cookies--xsrf) for how to copy these from the browser.

### Optional — Stream Chat

| Variable | Default | Description |
|----------|---------|-------------|
| `AKIFLOW_STREAM_API_KEY` | `2avyy6etvgah` | Stream.io API key used by `query_chat_channel()`. |

### Optional — HTTP server

Used when running `akiflow serve` (or when starting the server programmatically). CLI flags override these.

| Variable | Default | Description |
|----------|---------|-------------|
| `AKIFLOW_SERVE_HOST` | `127.0.0.1` | Bind host. |
| `AKIFLOW_SERVE_PORT` | `8765` | Bind port. |
| `AKIFLOW_SERVE_API_KEY` | (none) | If set, requests must include `X-API-Key` header with this value. |

## .env file

Create a `.env` file (e.g. from `.env.example`) in the project root or your working directory. Do **not** commit `.env`; it is in `.gitignore`.

**Minimal `.env`:**

```env
AKIFLOW_TOKEN=eyJ...
```

**Example with optional values:**

```env
AKIFLOW_TOKEN=eyJ...
# AKIFLOW_BASE_URL=https://aki.akiflow.com
# AKIFLOW_BASE_URL_V5=https://api.akiflow.com
# AKIFLOW_PLATFORM=mac
# AKIFLOW_VERSION=2.67.9
# AKIFLOW_XSRF_TOKEN=...
# AKIFLOW_COOKIE=...
# AKIFLOW_SERVE_HOST=127.0.0.1
# AKIFLOW_SERVE_PORT=8765
# AKIFLOW_SERVE_API_KEY=your-secret
```

The package does not install a dotenv loader for other apps; it only reads `.env` in the CLI and server code. In your own Python scripts, either rely on the same directory and the CLI’s loading behaviour or set variables in the shell / your own env loader.

## CLI options (summary)

| Command | Option | Description |
|---------|--------|-------------|
| `akiflow serve` | `--host HOST` | Bind host (default 127.0.0.1). |
| `akiflow serve` | `--port PORT` | Port (default 8765). |
| `akiflow serve` | `--api-key KEY` | Require `X-API-Key: KEY` on each request. |
| `akiflow task create` | `--list-id UUID` | List (project) ID. |
| `akiflow task create` | `--date YYYY-MM-DD` | Task date. |
| `akiflow task create` | `--datetime ISO8601` | Scheduled datetime. |
| `akiflow task create` | `--datetime-tz TZ` | Timezone (default Australia/Melbourne). |
| `akiflow task create` | `--description TEXT` | Description. |
| `akiflow task create` | `--duration N` | Duration in seconds. |
| `akiflow task create` | `--tags-ids ID ...` | Tag UUIDs. |
| `akiflow task create` | `--json` | Output full API response as JSON. |
| `akiflow task list` | `--limit N` | Max tasks (default 100). |
| `akiflow task list` | `--json` | Output raw API response as JSON. |
| `akiflow task update` | `--title`, `--description`, etc. | Fields to update. |
| `akiflow task update` | `--done` | Mark task as done. |
| `akiflow task update` | `--json` | Output full API response as JSON. |

Full usage: [Usage — CLI](usage.md#2-cli-akiflow).
