"""
Unofficial Akiflow API client. Call from Python or use the CLI / HTTP server.

  from akiflow_api import create_task, list_tasks
  create_task("Buy milk", listId="...")

  # Or install and run: akiflow task create "Buy milk"
  # Or run the server: akiflow serve  →  POST /tasks to create tasks
"""

from akiflow_api.client import (
    create_task,
    list_tasks,
    patch_tasks,
    get_me,
    list_calendars,
    list_labels,
    list_tags,
    list_accounts,
    is_token_expired,
    get_token_expiry_utc,
    require_token,
)

__all__ = [
    "create_task",
    "list_tasks",
    "patch_tasks",
    "get_me",
    "list_calendars",
    "list_labels",
    "list_tags",
    "list_accounts",
    "is_token_expired",
    "get_token_expiry_utc",
    "require_token",
]
