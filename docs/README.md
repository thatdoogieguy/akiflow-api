# Documentation

This folder contains all documentation for the **akiflow-api** project: an unofficial, reverse-engineered client and API layer for [Akiflow](https://web.akiflow.com).

## Quick links

| Document | Description |
|----------|-------------|
| [Installation](installation.md) | Prerequisites, installing the package, optional extras, first-time token setup |
| [Usage](usage.md) | Using the API from **Python**, the **CLI**, and the **HTTP server** (with examples) |
| [Configuration](configuration.md) | Environment variables (`.env`) and CLI/server options |
| [Auth and tokens](auth.md) | How authentication works, getting a token, login script, token expiry |
| [API overview](api-overview.md) | Base URLs, headers, and high-level notes on the reverse-engineered API |
| [Endpoints](endpoints/README.md) | Index of documented endpoints (tasks, calendars, user, chat, etc.) |

## Document summary

- **Installation** — Get the package installed and your first Bearer token into `.env`. Required reading before using Python, CLI, or HTTP.
- **Usage** — Day-to-day reference: Python imports and examples, full CLI command reference, HTTP server endpoints and `curl` examples.
- **Configuration** — All `AKIFLOW_*` env vars and what they do; `--host`, `--port`, `--api-key` for the server.
- **Auth** — Where the token comes from, the browser login script, manual copy from DevTools, and optional cookies/XSRF for web.akiflow.com.
- **API overview** — Technical summary of the three API hosts and required headers (for contributors or custom integrations).
- **Endpoints** — Per-endpoint docs (method, path, request/response) under `endpoints/` (e.g. [tasks](endpoints/tasks.md), [user](endpoints/user.md)).

## Contributing to the docs

When you add or change an endpoint in the client, update the matching file under `endpoints/` and the index in `endpoints/README.md`. Keep [api-overview.md](api-overview.md) in sync with base URLs and auth.
