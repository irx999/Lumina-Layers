"""Opt-in, single-operator Workshop access for private source deployments."""

from __future__ import annotations

import base64
import hashlib
import hmac
import os
from pathlib import Path
from urllib.parse import urlsplit

from starlette.applications import Starlette
from starlette.datastructures import Headers
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send


def configure_private_workshop(app: Starlette) -> None:
    """Install the gate only when a canonical origin and credential file are set."""
    origin = os.environ.get("LUMINA_PRIVATE_WORKSHOP_ORIGIN", "").strip()
    secret = os.environ.get("LUMINA_PRIVATE_WORKSHOP_PASSWORD_FILE", "").strip()
    if not origin and not secret:
        return
    if not origin or not secret:
        raise ValueError("Private Workshop requires both an origin and a password file.")
    parsed = urlsplit(origin)
    port = parsed.port
    host = parsed.hostname
    authority = f"[{host}]" if host and ":" in host else host
    default_port = 443 if parsed.scheme == "https" else 80
    if port and port != default_port:
        authority = f"{authority}:{port}"
    if (
        not host or parsed.scheme not in {"https", "http"}
        or origin != f"{parsed.scheme}://{authority}"
        or (parsed.scheme == "http" and host not in {"127.0.0.1", "::1", "localhost"})
    ):
        raise ValueError("Private Workshop origin must be canonical HTTPS or loopback HTTP.")
    password = Path(secret).read_bytes().rstrip(b"\r\n")
    if len(password) < 24 or not all(33 <= byte <= 126 for byte in password):
        raise ValueError("Private Workshop password must have at least 24 printable ASCII characters.")
    app.add_middleware(
        PrivateWorkshopMiddleware,
        origin=origin,
        authority=authority,
        credential_hash=hashlib.sha256(b"lumina:" + password).digest(),
    )


class PrivateWorkshopMiddleware:
    """Require an operator login before accessing the UI, APIs, or downloads."""

    def __init__(self, app: ASGIApp, *, origin: str, authority: str, credential_hash: bytes):
        self.app = app
        self.origin = origin
        self.authority = authority
        self.credential_hash = credential_hash

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "websocket":
            await send({"type": "websocket.close", "code": 1008})
            return
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        headers = Headers(scope=scope)
        if scope["method"] == "GET" and scope["path"] == "/api/health" and headers.get("host") == "127.0.0.1:8000":
            # Keep an origin-independent health probe without exposing app data.
            await self.app(scope, receive, send)
            return
        origins = headers.getlist("origin")
        fetch_site = headers.get("sec-fetch-site", "").lower()
        cross_origin = fetch_site not in {"", "none", "same-origin"}
        navigation = (
            scope["method"] in {"GET", "HEAD"}
            and headers.get("sec-fetch-mode") == "navigate"
            and headers.get("sec-fetch-dest") == "document"
        )
        if (
            headers.getlist("host") != [self.authority]
            or (origins and origins != [self.origin])
            or (cross_origin and not navigation)
            or headers.get("sec-fetch-dest") in {"iframe", "frame", "object", "embed"}
        ):
            await JSONResponse({"detail": "Private Workshop origin denied."}, status_code=403)(
                scope, receive, send
            )
            return

        scheme, _, token = headers.get("authorization", "").partition(" ")
        try:
            presented = base64.b64decode(token, validate=True) if scheme.lower() == "basic" else b""
        except ValueError:
            presented = b""
        if not hmac.compare_digest(hashlib.sha256(presented).digest(), self.credential_hash):
            await JSONResponse(
                {"detail": "Sign in to the private Lumina instance."},
                status_code=401,
                headers={"WWW-Authenticate": 'Basic realm="Lumina Studio"', "Cache-Control": "no-store"},
            )(scope, receive, send)
            return

        scope.setdefault("state", {})["private_workshop_authenticated"] = True

        async def private_send(message: Message) -> None:
            if message["type"] == "http.response.start":
                response_headers = [
                    (key, value) for key, value in message.get("headers", [])
                    if key.lower() not in {b"cache-control", b"x-frame-options"}
                ]
                message["headers"] = response_headers + [
                    (b"cache-control", b"no-store"),
                    (b"x-frame-options", b"DENY"),
                ]
            await send(message)

        await self.app(scope, receive, private_send)
