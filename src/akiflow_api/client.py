"""
Minimal Akiflow API client (reverse-engineered).
Set AKIFLOW_BASE_URL and AKIFLOW_TOKEN in .env. Token is Bearer JWT from DevTools.
"""

import base64
import json
import os
from typing import Any, Optional

import requests

# aki.akiflow.com: user/me, chat; api.akiflow.com: v5; web.akiflow.com: /api/v2
DEFAULT_BASE_URL = "https://aki.akiflow.com"
DEFAULT_BASE_URL_V5 = "https://api.akiflow.com"
DEFAULT_BASE_URL_WEB = "https://web.akiflow.com"
AKIFLOW_CLIENT_ID = "7a513f56-b4c4-4ab9-93aa-c19957985e56"


def _base_url(use_v5: bool = False, use_web: bool = False) -> str:
    if use_web:
        return os.environ.get("AKIFLOW_BASE_URL_WEB", DEFAULT_BASE_URL_WEB).rstrip("/")
    if use_v5:
        return os.environ.get("AKIFLOW_BASE_URL_V5", DEFAULT_BASE_URL_V5).rstrip("/")
    return os.environ.get("AKIFLOW_BASE_URL", DEFAULT_BASE_URL).rstrip("/")


def _headers(use_web: bool = False) -> dict[str, str]:
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "akiflow-client-id": AKIFLOW_CLIENT_ID,
        "akiflow-platform": os.environ.get("AKIFLOW_PLATFORM", "mac"),
        "akiflow-version": os.environ.get("AKIFLOW_VERSION", "2.67.9"),
        "referer": "https://web.akiflow.com/",
    }
    if not use_web:
        headers["origin"] = "https://web.akiflow.com"
    token = os.environ.get("AKIFLOW_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if use_web:
        xsrf = os.environ.get("AKIFLOW_XSRF_TOKEN")
        if xsrf:
            headers["x-xsrf-token"] = xsrf
        cookie = os.environ.get("AKIFLOW_COOKIE")
        if cookie:
            headers["Cookie"] = cookie
    return headers


def _request(
    method: str,
    path: str,
    *,
    params: Optional[dict[str, Any]] = None,
    json: Optional[dict[str, Any]] = None,
    use_v5: bool = False,
    use_web: bool = False,
) -> requests.Response:
    base = _base_url(use_v5=use_v5, use_web=use_web)
    url = f"{base}{path}"
    return requests.request(
        method,
        url,
        headers=_headers(use_web=use_web),
        params=params,
        json=json,
        timeout=30,
    )


# --- Auth helpers ---


def _decode_jwt_payload(token: str) -> dict[str, Any]:
    """Decode JWT payload without verification (read-only, for exp)."""
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return {}
        payload_b64 = parts[1]
        payload_b64 += "=="[: (4 - len(payload_b64) % 4) % 4]
        return json.loads(base64.urlsafe_b64decode(payload_b64))
    except Exception:
        return {}


def get_token_expiry_utc() -> Optional[float]:
    """Return the current token's expiry as Unix timestamp (UTC), or None if no token / invalid."""
    token = os.environ.get("AKIFLOW_TOKEN")
    if not token:
        return None
    payload = _decode_jwt_payload(token)
    exp = payload.get("exp")
    return float(exp) if exp is not None else None


def is_token_expired(buffer_seconds: float = 60) -> bool:
    """Return True if AKIFLOW_TOKEN is missing, invalid, or expired (or expires within buffer_seconds)."""
    import time
    exp = get_token_expiry_utc()
    if exp is None:
        return True
    return (time.time() + buffer_seconds) >= exp


def require_token() -> None:
    """Raise ValueError if no token or token is expired. Call before long-running scripts."""
    if is_token_expired():
        exp = get_token_expiry_utc()
        if exp is None:
            raise ValueError(
                "AKIFLOW_TOKEN is missing or invalid. Copy a Bearer token from DevTools (see docs/auth.md)."
            )
        raise ValueError(
            "AKIFLOW_TOKEN has expired. Copy a new Bearer token from web.akiflow.com DevTools (see docs/auth.md)."
        )


# --- User-facing API ---


def get_me() -> dict[str, Any]:
    """Get current user profile. GET /user/me on aki.akiflow.com."""
    r = _request("GET", "/user/me")
    r.raise_for_status()
    return r.json()


def get_user_v2() -> dict[str, Any]:
    """Get current user (v2). GET /api/v2/user on web.akiflow.com.
    May require AKIFLOW_XSRF_TOKEN and AKIFLOW_COOKIE from browser if Bearer alone returns 401/403.
    """
    r = _request("GET", "/api/v2/user", use_web=True)
    r.raise_for_status()
    return r.json()


def get_chat_token() -> dict[str, Any]:
    """Get a token for chat / Aki. POST /api/v1/chat/token."""
    r = _request("POST", "/api/v1/chat/token")
    r.raise_for_status()
    return r.json()


# Stream Chat (Akiflow's Aki backend)
STREAM_CHAT_BASE = "https://chat.stream-io-api.com"
STREAM_API_KEY = "2avyy6etvgah"  # Akiflow Stream app key (override with AKIFLOW_STREAM_API_KEY)


def query_chat_channel(
    *,
    channel_id: Optional[str] = None,
    chat_token: Optional[str] = None,
    user_id: Optional[int] = None,
    connection_id: Optional[str] = None,
    state: bool = True,
    watch: bool = True,
    presence: bool = False,
) -> dict[str, Any]:
    """Query the Aki chat channel via Stream.io. Uses token and channel from get_chat_token().
    If channel_id or chat_token are omitted, calls get_chat_token() to obtain them.
    If user_id is omitted, calls get_me() to get current user id.
    """
    if channel_id is None or chat_token is None:
        ct = get_chat_token()
        channel_id = channel_id or ct.get("channel", {}).get("id")
        chat_token = chat_token or ct.get("token")
    if channel_id is None or chat_token is None:
        raise ValueError("channel_id and chat_token required (or call get_chat_token() first)")
    if user_id is None:
        me = get_me()
        user_id = me.get("data", {}).get("id")
    if user_id is None:
        raise ValueError("user_id required (or call get_me() first)")
    api_key = os.environ.get("AKIFLOW_STREAM_API_KEY", STREAM_API_KEY)
    path = f"/channels/messaging/{channel_id}/query"
    params: dict[str, str] = {"user_id": str(user_id), "api_key": api_key}
    if connection_id:
        params["connection_id"] = connection_id
    url = f"{STREAM_CHAT_BASE}{path}"
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "authorization": chat_token,
        "stream-auth-type": "jwt",
        "origin": "https://web.akiflow.com",
        "referer": "https://web.akiflow.com/",
    }
    body = {"data": {}, "state": state, "watch": watch, "presence": presence}
    r = requests.request("POST", url, headers=headers, params=params, json=body, timeout=30)
    r.raise_for_status()
    return r.json()


def list_calendars(
    limit: int = 2500,
    sync_token: Optional[str] = None,
) -> dict[str, Any]:
    """List calendars. GET /v5/calendars on api.akiflow.com."""
    params: dict[str, Any] = {"limit": limit}
    if sync_token:
        params["sync_token"] = sync_token
    r = _request("GET", "/v5/calendars", params=params, use_v5=True)
    r.raise_for_status()
    return r.json()


def list_events(
    per_page: int = 2500,
    with_deleted: bool = False,
    updated_after: Optional[str] = None,
) -> dict[str, Any]:
    """List calendar events. GET /v3/events on api.akiflow.com.
    updated_after: ISO 8601 datetime string for incremental sync.
    """
    params: dict[str, Any] = {"per_page": per_page, "with_deleted": with_deleted}
    if updated_after:
        params["updatedAfter"] = updated_after
    r = _request("GET", "/v3/events", params=params, use_v5=True)
    r.raise_for_status()
    return r.json()


def list_events_modifiers(
    per_page: int = 2500,
    with_deleted: bool = False,
    updated_after: Optional[str] = None,
) -> dict[str, Any]:
    """List event modifiers (recurrence overrides, etc.). GET /v3/events/modifiers on api.akiflow.com."""
    params: dict[str, Any] = {"per_page": per_page, "with_deleted": with_deleted}
    if updated_after:
        params["updatedAfter"] = updated_after
    r = _request("GET", "/v3/events/modifiers", params=params, use_v5=True)
    r.raise_for_status()
    return r.json()


def list_accounts(
    limit: int = 2500,
    sync_token: Optional[str] = None,
) -> dict[str, Any]:
    """List linked accounts (connectors). GET /v5/accounts on api.akiflow.com."""
    params: dict[str, Any] = {"limit": limit}
    if sync_token:
        params["sync_token"] = sync_token
    r = _request("GET", "/v5/accounts", params=params, use_v5=True)
    r.raise_for_status()
    return r.json()


def list_time_slots(
    limit: int = 2500,
    sync_token: Optional[str] = None,
) -> dict[str, Any]:
    """List time slots. GET /v5/time_slots on api.akiflow.com."""
    params: dict[str, Any] = {"limit": limit}
    if sync_token:
        params["sync_token"] = sync_token
    r = _request("GET", "/v5/time_slots", params=params, use_v5=True)
    r.raise_for_status()
    return r.json()


def list_labels(
    limit: int = 2500,
    sync_token: Optional[str] = None,
) -> dict[str, Any]:
    """List labels. GET /v5/labels on api.akiflow.com."""
    params: dict[str, Any] = {"limit": limit}
    if sync_token:
        params["sync_token"] = sync_token
    r = _request("GET", "/v5/labels", params=params, use_v5=True)
    r.raise_for_status()
    return r.json()


def list_contacts(
    limit: int = 2500,
    sync_token: Optional[str] = None,
) -> dict[str, Any]:
    """List contacts. GET /v5/contacts on api.akiflow.com."""
    params: dict[str, Any] = {"limit": limit}
    if sync_token:
        params["sync_token"] = sync_token
    r = _request("GET", "/v5/contacts", params=params, use_v5=True)
    r.raise_for_status()
    return r.json()


def list_tags(
    limit: int = 2500,
    sync_token: Optional[str] = None,
) -> dict[str, Any]:
    """List tags. GET /v5/tags on api.akiflow.com."""
    params: dict[str, Any] = {"limit": limit}
    if sync_token:
        params["sync_token"] = sync_token
    r = _request("GET", "/v5/tags", params=params, use_v5=True)
    r.raise_for_status()
    return r.json()


def register_client(
    os: str = "Mac-web",
    release: Optional[str] = None,
    os_version: Optional[str] = None,
) -> dict[str, Any]:
    """Register or upsert this client. POST /v5/clients on api.akiflow.com."""
    payload: dict[str, Any] = {
        "id": AKIFLOW_CLIENT_ID,
        "os": os,
        "release": release or os.environ.get("AKIFLOW_VERSION", "2.67.9"),
    }
    if os_version is not None:
        payload["os_version"] = os_version
    r = _request("POST", "/v5/clients", json=payload, use_v5=True)
    r.raise_for_status()
    return r.json()


def ai_get_project(
    title: str,
    links: Optional[list[Any]] = None,
    connector_id: Optional[str] = None,
    doc: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Get AI-suggested project for a title. POST /ai/get-project/ on api.akiflow.com.
    Returns e.g. {"method": 10} (method is an enum/code).
    """
    payload: dict[str, Any] = {
        "title": title,
        "links": links if links is not None else [],
        "connector_id": connector_id,
        "doc": doc,
    }
    r = _request("POST", "/ai/get-project/", json=payload, use_v5=True)
    r.raise_for_status()
    return r.json()


def patch_user_settings(settings: dict[str, Any]) -> dict[str, Any]:
    """Update user settings. PATCH /v5/user/settings on api.akiflow.com.
    Pass settings dict (e.g. {"general": [{"key": "...", "value": ..., "updatedAt": ms}]}).
    """
    payload = {
        "client_id": AKIFLOW_CLIENT_ID,
        "settings": settings,
    }
    r = _request("PATCH", "/v5/user/settings", json=payload, use_v5=True)
    r.raise_for_status()
    return r.json()


def list_tasks(
    limit: int = 2500,
    sync_token: Optional[str] = None,
) -> dict[str, Any]:
    """List tasks. GET /v5/tasks on api.akiflow.com."""
    params: dict[str, Any] = {"limit": limit}
    if sync_token:
        params["sync_token"] = sync_token
    r = _request("GET", "/v5/tasks", params=params, use_v5=True)
    r.raise_for_status()
    return r.json()


def patch_tasks(tasks: list[dict[str, Any]]) -> dict[str, Any]:
    """Update one or more tasks. PATCH /v5/tasks on api.akiflow.com.
    Pass a list of task objects; each must include 'id' for existing tasks.
    Returns success, message, data (updated tasks), failed (list of failures).
    """
    r = _request("PATCH", "/v5/tasks", json=tasks, use_v5=True)
    r.raise_for_status()
    return r.json()


def create_task(title: str, **kwargs: Any) -> dict[str, Any]:
    """Create a task via PATCH /v5/tasks. Uses a new uuid and minimal defaults; pass kwargs to set listId, date, duration, etc. Returns same shape as patch_tasks (success, message, data, failed)."""
    import time
    import uuid
    now_ms = int(time.time() * 1000)
    now_iso = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime())
    payload: dict[str, Any] = {
        "id": str(uuid.uuid4()),
        "title": title,
        "status": kwargs.pop("status", 2),
        "sorting": kwargs.pop("sorting", now_ms),
        "sorting_label": kwargs.pop("sorting_label", now_ms),
        "duration": kwargs.pop("duration", 0),
        "date": kwargs.pop("date", time.strftime("%Y-%m-%d")),
        "datetime": kwargs.pop("datetime", None),
        "datetime_tz": kwargs.pop("datetime_tz", "Australia/Melbourne"),
        "plan_unit": None,
        "plan_period": None,
        "tags_ids": kwargs.pop("tags_ids", []),
        "section_id": kwargs.pop("section_id", None),
        "time_slot_id": None,
        "description": kwargs.pop("description", None),
        "links": kwargs.pop("links", []),
        "done": False,
        "done_at": None,
        "data": {},
        "original_date": None,
        "original_datetime": None,
        "recurring_id": None,
        "recurrence": None,
        "search_text": "",
        "due_date": kwargs.pop("due_date", None),
        "calendar_id": kwargs.pop("calendar_id", None),
        "recurrence_version": None,
        "content": None,
        "origin": None,
        "connector_id": None,
        "origin_id": None,
        "origin_account_id": None,
        "doc": None,
        "trashed_at": None,
        "global_created_at": now_iso,
        "deleted_at": None,
        "global_list_id_updated_at": None,
        "global_tags_ids_updated_at": now_iso,
        "global_updated_at": now_iso,
    }
    payload.update(kwargs)
    return patch_tasks([payload])
