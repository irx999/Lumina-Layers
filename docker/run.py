"""Start the fork's Compose deployment without changing the source/Electron entry."""

from __future__ import annotations

import os

import uvicorn

from api.app import app
from api_server import _resolve_server_bind
from private_workshop import configure_container_workshop


if __name__ == "__main__":
    configure_container_workshop(app)
    host, port = _resolve_server_bind(os.environ)
    uvicorn.run(app, host=host, port=port)
