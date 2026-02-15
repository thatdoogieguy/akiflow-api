"""
CLI for creating/updating Akiflow tasks. Call from shell scripts, cron, Alfred, etc.

  akiflow task create "Buy milk"
  akiflow task create "Meeting" --list-id UUID --date 2025-03-01
  akiflow task list
  akiflow task update TASK_ID --title "New title" --done
"""

import argparse
import json
import os
import sys
from pathlib import Path

# Load .env from project root when run as script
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


def main() -> int:
    _load_dotenv()

    parser = argparse.ArgumentParser(
        prog="akiflow",
        description="Create and update Akiflow tasks. Set AKIFLOW_TOKEN in .env or run scripts/login_and_save_token.py first.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # task create "Title" [--list-id ID] [--date YYYY-MM-DD] [--description ...] [--duration 900] ...
    task_parser = sub.add_parser("task", help="Task operations")
    task_sub = task_parser.add_subparsers(dest="task_command", required=True)

    create_p = task_sub.add_parser("create", help="Create a task")
    create_p.add_argument("title", help="Task title")
    create_p.add_argument("--list-id", dest="listId", metavar="UUID", help="List (project) ID")
    create_p.add_argument("--date", help="Date YYYY-MM-DD")
    create_p.add_argument("--datetime", help="Scheduled datetime (ISO 8601)")
    create_p.add_argument("--datetime-tz", dest="datetime_tz", default="Australia/Melbourne", help="Timezone (default: Australia/Melbourne)")
    create_p.add_argument("--description", help="Task description")
    create_p.add_argument("--duration", type=int, help="Duration in seconds (e.g. 900 = 15 min)")
    create_p.add_argument("--tags-ids", dest="tags_ids", metavar="ID", nargs="*", default=None, help="Tag UUIDs")
    create_p.add_argument("--json", action="store_true", help="Output full API response as JSON")

    list_p = task_sub.add_parser("list", help="List tasks")
    list_p.add_argument("--limit", type=int, default=100, help="Max tasks (default 100)")
    list_p.add_argument("--json", action="store_true", help="Output raw API response as JSON")

    update_p = task_sub.add_parser("update", help="Update a task by id")
    update_p.add_argument("task_id", help="Task UUID")
    update_p.add_argument("--title", help="New title")
    update_p.add_argument("--description", help="New description")
    update_p.add_argument("--date", help="Date YYYY-MM-DD")
    update_p.add_argument("--datetime", help="Scheduled datetime (ISO 8601)")
    update_p.add_argument("--duration", type=int, help="Duration in seconds")
    update_p.add_argument("--list-id", dest="listId", metavar="UUID", help="Move to list")
    update_p.add_argument("--done", action="store_true", help="Mark as done")
    update_p.add_argument("--json", action="store_true", help="Output full API response as JSON")

    # serve
    serve_p = sub.add_parser("serve", help="Run HTTP server for webhooks (requires: pip install akiflow-api[server])")
    serve_p.add_argument("--host", default="127.0.0.1", help="Bind host (default 127.0.0.1)")
    serve_p.add_argument("--port", type=int, default=8765, help="Port (default 8765)")
    serve_p.add_argument("--api-key", dest="api_key", metavar="KEY", help="Require X-API-Key header (recommended if exposed)")

    args = parser.parse_args()

    if args.command == "serve":
        return _run_serve(args)

    from akiflow_api.client import create_task, list_tasks, patch_tasks, require_token

    require_token()

    if args.command == "task":
        if args.task_command == "create":
            kwargs = {}
            if getattr(args, "listId", None):
                kwargs["listId"] = args.listId
            if getattr(args, "date", None):
                kwargs["date"] = args.date
            if getattr(args, "datetime", None):
                kwargs["datetime"] = args.datetime
            if getattr(args, "datetime_tz", None):
                kwargs["datetime_tz"] = args.datetime_tz
            if getattr(args, "description", None):
                kwargs["description"] = args.description
            if getattr(args, "duration", None) is not None:
                kwargs["duration"] = args.duration
            if getattr(args, "tags_ids", None) is not None:
                kwargs["tags_ids"] = args.tags_ids
            out = create_task(args.title, **kwargs)
            if args.json:
                print(json.dumps(out, indent=2))
            else:
                data = out.get("data") or []
                if data:
                    t = data[0]
                    print("Created:", t.get("id"), t.get("title"))
                else:
                    print("Create response:", out.get("message", out))
            return 0

        if args.task_command == "list":
            out = list_tasks(limit=args.limit)
            if args.json:
                print(json.dumps(out, indent=2))
            else:
                tasks = out.get("data") or []
                for t in tasks[:50]:
                    tid = t.get("id", "")
                    title = (t.get("title") or "")[:60]
                    date = t.get("date") or ""
                    done = "✓" if t.get("done") else " "
                    print(f"  {done} {tid[:8]}...  {date}  {title}")
                if len(tasks) > 50:
                    print(f"  ... and {len(tasks) - 50} more (use --json for full output)")
            return 0

        if args.task_command == "update":
            updates = {"id": args.task_id}
            if getattr(args, "title", None) is not None:
                updates["title"] = args.title
            if getattr(args, "description", None) is not None:
                updates["description"] = args.description
            if getattr(args, "date", None) is not None:
                updates["date"] = args.date
            if getattr(args, "datetime", None) is not None:
                updates["datetime"] = args.datetime
            if getattr(args, "duration", None) is not None:
                updates["duration"] = args.duration
            if getattr(args, "listId", None) is not None:
                updates["listId"] = args.listId
            if getattr(args, "done", None):
                import time
                updates["done"] = True
                updates["done_at"] = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime())
            out = patch_tasks([updates])
            if args.json:
                print(json.dumps(out, indent=2))
            else:
                data = out.get("data") or []
                if data:
                    print("Updated:", data[0].get("id"), data[0].get("title"))
                else:
                    print("Update response:", out.get("message", out))
            return 0

    return 0


def _run_serve(args: argparse.Namespace) -> int:
    try:
        from akiflow_api.server import run
        run(host=args.host, port=args.port, api_key=getattr(args, "api_key", None))
    except ImportError as e:
        print("Install server deps: pip install akiflow-api[server]", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
