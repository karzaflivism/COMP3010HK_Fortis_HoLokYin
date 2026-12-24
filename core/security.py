"""API authentication, CORS policy and signed download links.

Before this module Fortis had no authentication and CORS allowed every
origin. Anyone who could reach the port (e.g. a server started with
--host 0.0.0.0) could read every engagement, upload and report; and ANY web
page open in the user's browser could call the API on 127.0.0.1, including
/api/open-path, which asks the OS to open an arbitrary local file.

Now:
  * every API request needs the per-installation token, sent as
    "Authorization: Bearer <token>" (or "X-Fortis-Token: <token>");
  * the token is FORTIS_API_TOKEN, or a random 256-bit value generated on first
    start and stored in <data dir>/api_token with owner-only permissions;
  * only the UI shell (/, /ui/*) is served without a token; the UI receives the
    token through the URL fragment (#token=...) which browsers never send to
    the server, so it does not end up in access logs;
  * report downloads opened in the system browser use short-lived HMAC-signed
    links instead of the token;
  * CORS is closed by default (the UI is same-origin and needs none);
    FORTIS_CORS_ORIGINS="https://a.example,https://b.example" opens it explicitly.

FORTIS_AUTH=0 disables authentication (tests, single-user debugging).
"""
from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import stat
import time
from typing import List, Optional
from urllib.parse import parse_qs

from .config import settings

_PUBLIC_EXACT = {"/", "/favicon.ico", "/health"}  # /health: liveness probe for the launcher
_PUBLIC_PREFIXES = ("/ui/",)
_SIGNED_PREFIXES = ("/report/download/",)
SIGNED_URL_TTL = 600  # seconds

_token_cache: Optional[str] = None


def auth_enabled() -> bool:
    return os.getenv("FORTIS_AUTH", "1").strip().lower() not in ("0", "false", "off", "no")


def token_path() -> str:
    from . import config as _cfg

    return os.path.join(_cfg.DATA_DIR, "api_token")


def get_api_token() -> str:
    """The installation's API token (env var wins, else persisted random token)."""
    global _token_cache
    env = os.getenv("FORTIS_API_TOKEN", "").strip()
    if env:
        return env
    if _token_cache:
        return _token_cache
    path = token_path()
    try:
        with open(path, encoding="utf-8") as f:
            tok = f.read().strip()
        if len(tok) >= 32:
            _token_cache = tok
            return tok
    except OSError:
        pass
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tok = secrets.token_urlsafe(32)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, stat.S_IRUSR | stat.S_IWUSR)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(tok)
    try:
        os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass
    _token_cache = tok
    return tok


def cors_origins() -> List[str]:
    raw = os.getenv("FORTIS_CORS_ORIGINS", "")
    return [o.strip() for o in raw.split(",") if o.strip() and o.strip() != "*"]


def _sign(path: str, exp: int) -> str:
    key = hashlib.sha256(("fortis-download|" + get_api_token()).encode()).digest()
    return hmac.new(key, f"{path}|{exp}".encode(), hashlib.sha256).hexdigest()


def signed_url(path: str, ttl: int = SIGNED_URL_TTL) -> str:
    if not path.startswith(_SIGNED_PREFIXES):
        raise ValueError("only report downloads can be signed")
    exp = int(time.time()) + ttl
    return f"{path}?exp={exp}&sig={_sign(path, exp)}"


def _valid_signature(path: str, query: str) -> bool:
    q = parse_qs(query)
    try:
        exp = int(q.get("exp", ["0"])[0])
        sig = q.get("sig", [""])[0]
    except ValueError:
        return False
    if exp < time.time():
        return False
    return _same(sig, _sign(path, exp))


def _same(presented: str, expected: str) -> bool:
    """Constant-time compare on bytes: hmac.compare_digest raises TypeError on
    non-ASCII str, which would turn a garbage token into HTTP 500 instead of 401."""
    return hmac.compare_digest(presented.encode("utf-8", "surrogateescape"),
                               expected.encode("utf-8"))


def _presented_token(headers) -> str:
    auth = headers.get("authorization", "")
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()
    return headers.get("x-fortis-token", "").strip()


def is_authorised(method: str, path: str, query: str, headers) -> bool:
    if not auth_enabled():
        return True
    if method == "OPTIONS" or path in _PUBLIC_EXACT or path.startswith(_PUBLIC_PREFIXES):
        return True
    if method == "GET" and path.startswith(_SIGNED_PREFIXES) and _valid_signature(path, query):
        return True
    presented = _presented_token(headers)
    return bool(presented) and _same(presented, get_api_token())


class TokenAuthMiddleware:
    """Pure-ASGI middleware (does not buffer streaming chat responses)."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope.get("headers", [])}
        if is_authorised(scope["method"], scope["path"], scope.get("query_string", b"").decode("latin-1"), headers):
            return await self.app(scope, receive, send)
        body = b'{"detail":"Missing or invalid Fortis API token."}'
        await send({"type": "http.response.start", "status": 401,
                    "headers": [(b"content-type", b"application/json"),
                                (b"www-authenticate", b"Bearer"),
                                (b"content-length", str(len(body)).encode())]})
        await send({"type": "http.response.body", "body": body})


def within(path: str, root: str) -> bool:
    """True when `path` resolves inside `root` (symlinks and .. resolved)."""
    try:
        p, r = os.path.realpath(path), os.path.realpath(root)
        return os.path.commonpath([p, r]) == r
    except ValueError:
        return False
