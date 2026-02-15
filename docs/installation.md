# Installation

This page covers how to install the **akiflow-api** package and get your first Bearer token so you can create and update Akiflow tasks from Python, the CLI, or the HTTP server.

## Prerequisites

- **Python 3.10+**
- An **Akiflow account** at [web.akiflow.com](https://web.akiflow.com)
- (Optional) **Playwright** and **Chromium** — only if you use the login script to capture a token in a browser

## Install the package

From the project root:

```bash
cd akiflow-api
pip install -e .
```

This installs the `akiflow-api` package in editable mode and registers the **`akiflow`** CLI command.

## Optional extras

- **HTTP server** (for webhooks, Zapier, n8n, or any HTTP client):

  ```bash
  pip install "akiflow-api[server]"
  ```

  Then you can run `akiflow serve`.

- **Login script** (browser-based token capture):

  ```bash
  pip install playwright
  playwright install chromium
  ```

  Then run `python scripts/login_and_save_token.py` to open a browser and save the token to `.env`.

## Environment and token

1. **Copy the example env file** (if you don’t already have a `.env`):

   ```bash
   cp .env.example .env
   ```

2. **Set your Bearer token** in `.env`:

   - **Option A (recommended):** Run the login script so it writes the token for you:

     ```bash
     python scripts/login_and_save_token.py
     ```

     Log in in the opened browser; when the app makes an API request, the script captures the token and updates `.env`.

   - **Option B:** Log in at web.akiflow.com, open DevTools → Network → pick any request to `aki.akiflow.com` or `api.akiflow.com`, copy the `Authorization: Bearer <token>` value, and set in `.env`:

     ```
     AKIFLOW_TOKEN=eyJ...
     ```

3. **Do not commit `.env`** — it is listed in `.gitignore`. Use `.env.example` as a template for which variables exist.

Details (token expiry, optional cookies/XSRF): [Auth and tokens](auth.md).

## Verifying the install

```bash
# CLI is available
akiflow --help
akiflow task create --help

# Python can import the package (run from repo root or any dir with .env)
python -c "from akiflow_api import create_task, list_tasks; print('OK')"
```

If you see “OK” and no import error, you’re set. Create a task with:

```bash
akiflow task create "Test task from CLI"
```

Or in Python:

```python
from akiflow_api import create_task
create_task("Test task from Python")
```

Next: [Usage](usage.md) for Python, CLI, and HTTP server reference.
