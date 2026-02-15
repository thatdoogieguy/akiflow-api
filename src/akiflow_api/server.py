"""
Optional HTTP server so external systems (Zapier, n8n, curl, IFTTT) can create/update
Akiflow tasks without running Python.

  pip install akiflow-api[server]
  akiflow serve --port 8765
  curl -X POST http://127.0.0.1:8765/tasks -H "Content-Type: application/json" -d '{"title": "From webhook"}'

If you expose the server, use --api-key KEY and send X-API-Key: KEY on each request.
"""

import os
import sys
from pathlib import Path


def _load_dotenv() -> None:
    for d in [Path.cwd(), Path(__file__).resolve().parent.parent.parent]:
        env_file = d / ".env"
        if env_file.exists():
            for line in env_file.read_text().splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, _, value = line.partition("=")
                key = key.strip()
                if key and key not in os.environ:
                    os.environ[key] = value.strip().strip('"').strip("'")
            break


def run(host: str = "127.0.0.1", port: int = 8765, api_key: str | None = None) -> None:
    _load_dotenv()

    from fastapi import FastAPI, Header, HTTPException
    from fastapi.responses import JSONResponse

    from akiflow_api.client import create_task, list_tasks, patch_tasks, require_token

    app = FastAPI(title="Akiflow API proxy", version="0.1.0")

    def check_auth(x_api_key: str | None = Header(None, alias="X-API-Key")) -> None:
        if api_key and x_api_key != api_key:
            raise HTTPException(status_code=401, detail="Invalid or missing X-API-Key")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/tasks")
    def get_tasks(
        limit: int = 100,
        x_api_key: str | None = Header(None, alias="X-API-Key"),
    ):
        check_auth(x_api_key)
        try:
            require_token()
            out = list_tasks(limit=limit)
            return out
        except ValueError as e:
            raise HTTPException(status_code=401, detail=str(e))

    @app.post("/tasks")
    def post_task(
        body: dict,
        x_api_key: str | None = Header(None, alias="X-API-Key"),
    ):
        check_auth(x_api_key)
        try:
            require_token()
            title = body.get("title")
            if not title:
                raise HTTPException(status_code=400, detail="title is required")
            kwargs = {}
            if "list_id" in body:
                kwargs["listId"] = body["list_id"]
            if "listId" in body:
                kwargs["listId"] = body["listId"]
            if "date" in body:
                kwargs["date"] = body["date"]
            if "datetime" in body:
                kwargs["datetime"] = body["datetime"]
            if "datetime_tz" in body:
                kwargs["datetime_tz"] = body["datetime_tz"]
            if "description" in body:
                kwargs["description"] = body["description"]
            if "duration" in body:
                kwargs["duration"] = int(body["duration"])
            if "tags_ids" in body:
                kwargs["tags_ids"] = body["tags_ids"]
            out = create_task(title, **kwargs)
            return out
        except ValueError as e:
            raise HTTPException(status_code=401, detail=str(e))

    @app.patch("/tasks")
    def patch_task(
        body: dict,
        x_api_key: str | None = Header(None, alias="X-API-Key"),
    ):
        check_auth(x_api_key)
        try:
            require_token()
            task_id = body.get("id")
            if not task_id:
                raise HTTPException(status_code=400, detail="id is required")
            updates = {"id": task_id}
            for key in ("title", "description", "date", "datetime", "duration", "listId", "done", "done_at"):
                if key in body:
                    updates[key] = body[key]
            out = patch_tasks([updates])
            return out
        except ValueError as e:
            raise HTTPException(status_code=401, detail=str(e))

    import uvicorn
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    run(
        host=os.environ.get("AKIFLOW_SERVE_HOST", "127.0.0.1"),
        port=int(os.environ.get("AKIFLOW_SERVE_PORT", "8765")),
        api_key=os.environ.get("AKIFLOW_SERVE_API_KEY"),
    )
