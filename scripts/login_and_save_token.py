#!/usr/bin/env python3
"""
Launch a browser (Chrome user agent), open Akiflow login, and capture the Bearer
token from the first API request after you log in. Writes AKIFLOW_TOKEN to .env.

Usage:
  python scripts/login_and_save_token.py
  # or: python -m scripts.login_and_save_token

Requires: pip install playwright && playwright install chromium

Use --debug to print every relevant request/response so we can see why token wasn't captured.
"""

import argparse
import json
import re
import sys
import time
from pathlib import Path

# Chrome on macOS user agent so Akiflow sees a normal browser
CHROME_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

# Where to find .env (project root = parent of scripts/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = PROJECT_ROOT / ".env"


def _update_env_file(token: str) -> None:
    """Set AKIFLOW_TOKEN in .env, creating or updating the file."""
    lines: list[str] = []
    if ENV_PATH.exists():
        content = ENV_PATH.read_text()
        for line in content.splitlines():
            if line.strip().startswith("#") or "=" not in line:
                lines.append(line)
                continue
            key = line.split("=", 1)[0].strip()
            if key == "AKIFLOW_TOKEN":
                lines.append(f'AKIFLOW_TOKEN={token}')
                continue
            lines.append(line)
    if not any(
        re.match(r"^\s*AKIFLOW_TOKEN\s*=", ln) for ln in lines
    ):
        if lines and not lines[-1].strip().endswith("\n") and lines[-1]:
            lines.append("")
        lines.append(f"AKIFLOW_TOKEN={token}")
    ENV_PATH.write_text("\n".join(lines) + "\n")
    print(f"Wrote AKIFLOW_TOKEN to {ENV_PATH}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Log in to Akiflow in a browser and save Bearer token to .env")
    parser.add_argument("--debug", action="store_true", help="Print every auth/API request and response seen")
    args = parser.parse_args()
    debug = args.debug

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(
            "Playwright is required. Install with:\n"
            "  pip install playwright\n"
            "  playwright install chromium",
            file=sys.stderr,
        )
        return 1

    token_captured: list[str | None] = [None]  # list so page-injected script can set it
    request_count = [0]  # use list so inner fn can mutate

    def on_response(response):
        url = response.url
        method = response.request.method
        status = response.status

        if token_captured[0]:
            return
        if "auth/email" not in url or method != "POST":
            return
        if status != 200:
            return

        # Read body once (consumable only once in some cases)
        try:
            body = response.json()
        except Exception:
            try:
                raw = response.body()
                body = json.loads(raw.decode("utf-8", errors="replace"))
            except Exception as e:
                if debug:
                    print(f"[DEBUG] auth/email response: could not parse JSON: {e}", flush=True)
                return

        if debug:
            print(f"[DEBUG] RESPONSE POST 200 auth/email — JSON keys: {list(body.keys())}", flush=True)
            if isinstance(body.get("data"), dict):
                print(f"        data keys: {list(body['data'].keys())}", flush=True)

        token = (
            body.get("token")
            or body.get("access_token")
            or (body.get("data") or {}).get("token")
            or (body.get("data") or {}).get("access_token")
        )
        if token and isinstance(token, str) and token.startswith("eyJ"):
            token_captured[0] = token
            print("\nCaptured Bearer token from login response.")

    def on_request(request):
        url = request.url
        request_count[0] += 1
        auth = request.headers.get("authorization") or request.headers.get("Authorization")
        # Debug: log every API request so we see if we're getting events at all
        if debug and ("api.akiflow.com" in url or "aki.akiflow.com" in url):
            print(f"[DEBUG] REQUEST #{request_count[0]} {request.method} {url[:85]} has_auth={bool(auth)}", flush=True)
        elif debug and request_count[0] <= 5:
            print(f"[DEBUG] REQUEST #{request_count[0]} {request.method} {url[:85]}", flush=True)
        if token_captured[0]:
            return
        if not auth:
            return
        # Only from web.akiflow.com (we only get tokens there)
        origin = request.headers.get("origin") or ""
        referer = request.headers.get("referer") or ""
        if "web.akiflow.com" not in origin and "web.akiflow.com" not in referer:
            return
        if auth.startswith("Bearer "):
            token = auth[7:].strip()
        else:
            token = auth.strip()
        if token and token.startswith("eyJ"):
            token_captured[0] = token
            print("\nCaptured Bearer token from request to", url[:70], "...")

    # Inject script so we capture token from inside the page (Playwright often hides Authorization header)
    INIT_SCRIPT = """
    (function() {
      if (window.__akiflow_token_captured) return;
      window.__akiflow_token_captured = true;
      function sendToken(value) {
        if (typeof value !== 'string' || !value.startsWith('eyJ')) return;
        if (window.__akiflow_send_token) window.__akiflow_send_token(value);
      }
      var origFetch = window.fetch;
      window.fetch = function(input, init) {
        var opts = (input && input instanceof Request) ? { headers: input.headers } : (init || {});
        var auth = null;
        if (opts && opts.headers) {
          if (opts.headers instanceof Headers) {
            auth = opts.headers.get('Authorization') || opts.headers.get('authorization');
          } else {
            auth = opts.headers['Authorization'] || opts.headers['authorization'];
          }
        }
        if (auth) {
          var t = auth.startsWith('Bearer ') ? auth.slice(7).trim() : auth;
          sendToken(t);
        }
        return origFetch.apply(this, arguments);
      };
      var origSet = XMLHttpRequest.prototype.setRequestHeader;
      XMLHttpRequest.prototype.setRequestHeader = function(name, value) {
        if (name.toLowerCase() === 'authorization' && value) {
          var t = value.startsWith('Bearer ') ? value.slice(7).trim() : value;
          sendToken(t);
        }
        return origSet.apply(this, arguments);
      };
    })();
    """

    def send_token_from_page(token: str) -> None:
        if isinstance(token, str) and token.startswith("eyJ") and not token_captured[0]:
            token_captured[0] = token
            print("\nCaptured Bearer token (from page).", flush=True)

    def on_route(route):
        """Intercept requests; only capture token from api/aki when the request is from web.akiflow.com."""
        req = route.request
        if token_captured[0]:
            route.continue_()
            return
        url = req.url
        if "api.akiflow.com" not in url and "aki.akiflow.com" not in url:
            route.continue_()
            return
        # Only capture when the request is from the Akiflow web app (we only get tokens there)
        origin = req.headers.get("origin") or ""
        referer = req.headers.get("referer") or ""
        if "web.akiflow.com" not in origin and "web.akiflow.com" not in referer:
            route.continue_()
            return
        auth = req.headers.get("authorization") or req.headers.get("Authorization")
        if debug:
            print(f"[DEBUG] ROUTE {req.method} {url[:80]} has_auth={bool(auth)}", flush=True)
        if auth:
            if auth.startswith("Bearer "):
                token = auth[7:].strip()
            else:
                token = auth.strip()
            if token.startswith("eyJ"):
                token_captured[0] = token
                print("\nCaptured Bearer token (from route).", flush=True)
        route.continue_()

    def attach_listeners(pg):
        pg.expose_function("__akiflow_send_token", send_token_from_page)
        pg.on("response", on_response)
        pg.on("request", on_request)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            user_agent=CHROME_UA,
            viewport={"width": 1280, "height": 900},
        )
        context.route("**/*", on_route)  # intercept first so we can read full request headers
        context.on("response", on_response)
        context.on("request", on_request)
        context.add_init_script(INIT_SCRIPT)  # run before app scripts so we can wrap fetch/XHR
        page = context.new_page()
        attach_listeners(page)
        context.on("page", attach_listeners)  # after first page, so new tabs (e.g. magic link) get listeners
        print("Opening https://web.akiflow.com — log in in the browser window.")
        print("If you open the magic link from email, open it in this same browser (same or new tab).")
        if debug:
            print("Debug: logging all auth/API requests and responses.", flush=True)
        page.goto("https://web.akiflow.com", wait_until="domcontentloaded")
        print(f"Listening for requests (seen {request_count[0]} so far). Log in; use --debug to log every API request.", flush=True)
        for _ in range(300):
            time.sleep(1)
            if token_captured[0]:
                break
        print(f"Done. Total requests seen: {request_count[0]}. Token captured: {bool(token_captured[0])}.", flush=True)
        browser.close()

    if not token_captured[0]:
        print(
            "No token was captured. Make sure you completed login (email → magic link → enter code).\n"
            "If you did, try opening a list or refreshing the page so the app sends an API request.\n"
            "Run with --debug to see which requests/responses were seen.",
            file=sys.stderr,
        )
        return 1

    _update_env_file(token_captured[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
