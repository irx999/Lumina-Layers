from stat import S_IMODE

import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from api.local_origin_guard import require_workshop_backend_access
from docker.private_workshop import configure_container_workshop


def test_compose_defaults_to_private_then_can_restore_restrictions(tmp_path, monkeypatch):
    monkeypatch.delenv("LUMINA_WORKSHOP_MODE", raising=False)
    monkeypatch.delenv("LUMINA_PRIVATE_WORKSHOP_PASSWORD_FILE", raising=False)
    origin = "https://studio.test"
    monkeypatch.setenv("LUMINA_PRIVATE_WORKSHOP_ORIGIN", origin)
    path = tmp_path / "workshop-access" / "password"

    def build() -> TestClient:
        app = FastAPI()

        @app.get("/module")
        def module(request: Request):
            require_workshop_backend_access(request)
            return {"ok": True}

        configure_container_workshop(app, data_dir=tmp_path)
        return TestClient(app, base_url=origin, client=("192.0.2.30", 50000))

    with build() as client:
        assert client.get("/module").status_code == 401
        password = path.read_text().strip()
        assert len(password) == 48
        assert S_IMODE(path.stat().st_mode) == 0o600
        assert client.get("/module", auth=("lumina", password)).status_code == 200

    monkeypatch.setenv("LUMINA_WORKSHOP_MODE", "restricted")
    with build() as client:
        assert path.read_text().strip() == password
        assert client.get("/module").status_code == 401
        assert client.get("/module", auth=("lumina", password)).status_code == 403

    monkeypatch.setenv("LUMINA_WORKSHOP_MODE", "typo")
    with pytest.raises(ValueError, match="private or restricted"):
        build()
