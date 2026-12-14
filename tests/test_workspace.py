import os
from contextlib import contextmanager
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.config import PROJECT_ROOT
from app.main import create_app
from app.services import workspace


def test_logged_out_has_no_access(tmp_path):
    with TestClient(create_app(tasks_dir=tmp_path / "tasks")) as client:
        for path in ("/", "/static/app.js", "/api/tasks", "/api/conversations", "/api/admin/users",
                     "/api/system/ai-config", "/api/assets/events", "/api/voc/events"):
            assert client.get(path).status_code == 401
        assert client.post("/api/agents/run", json={"message": "test", "capability": "qa"}).status_code == 401
        assert client.post("/api/auth/login", headers={"sec-fetch-site": "cross-site"}).status_code == 403


@pytest.fixture
def database(monkeypatch):
    if os.getenv("AUTOVOC_TEST_PG") != "1":
        pytest.skip("Set AUTOVOC_TEST_PG=1 for transactional PostgreSQL integration tests")
    schema = "workspace_test_" + uuid4().hex
    conn = workspace.db()
    try:
        conn.execute((PROJECT_ROOT / "schema/ai_workspace.sql").read_text(encoding="utf8").replace("ai_workspace", schema))

        @contextmanager
        def isolated():
            with conn.transaction():
                yield conn

        monkeypatch.setattr(workspace, "db", isolated)
        conn.execute("INSERT INTO users(username,display_name,role,password_hash) VALUES ('admin','管理','admin',%s)",
                     (workspace.hasher.hash("admin-test-only"),))
        yield conn
    finally:
        conn.rollback()
        conn.close()


def test_account_and_conversation_boundaries(database, tmp_path, monkeypatch):
    app = create_app(tasks_dir=tmp_path / "tasks")
    admin, alice, bob = (TestClient(app) for _ in range(3))
    login = "/api/auth/login"
    users = "/api/admin/users"
    assert admin.post(login, json={"username": "admin", "password": "admin-test-only"}).status_code == 200
    for name, client in (("alice", alice), ("bob", bob)):
        credentials = {"username": name, "password": "only-in-tests"}
        result = admin.post(users, json={**credentials, "display_name": name})
        assert result.status_code == 200 and "password_hash" not in result.text
        assert client.post(login, json={**credentials, "password": "wrong"}).status_code == 401
        assert client.post(login, json=credentials).status_code == 200
        for url in (users, "/api/admin/runs", "/api/system/ai-config", "/api/tasks", "/api/assets/events",
                    "/api/system/agent-error-questions", "/api/profiles/kols", "/api/competitors/accounts"):
            assert client.get(url).status_code == 403
    seen = []

    def dispatch(*args, **kwargs):
        seen.append(kwargs["history"])
        return {"answer": "私有回答", "status": "answered"}

    monkeypatch.setattr("app.routers.agents.dispatch_agent", dispatch)
    body = {"capability": "qa", "message": "私有问题"}
    cid = alice.post("/api/agents/run", json=body).json()["conversation_id"]
    path = f"/api/conversations/{cid}"
    body["conversation_id"] = cid
    assert bob.get("/api/conversations").json() == []
    assert bob.get(path).status_code == bob.delete(path).status_code == 404
    assert bob.patch(path, json={"title": "改名"}).status_code == 404
    assert bob.post("/api/agents/run", json=body).status_code == 404
    assert alice.post("/api/agents/run", json=body).status_code == 200
    assert seen[-1][-1]["content"] == "私有回答"
    assert len(alice.get(path).json()) == 4
    assert alice.patch(path, json={"title": "改名"}).status_code == 200
    assert alice.delete(path).status_code == 200
    assert alice.get(path).status_code == 404
    audit = admin.get("/api/admin/runs?q=alice").json()
    assert audit["total"] == 2 and audit["people"] == 1
    assert admin.get("/api/admin/runs/" + str(audit["rows"][0]["id"])).json()["answer"] == "私有回答"
    uid = alice.get("/api/auth/me").json()["id"]
    assert admin.patch(f"{users}/{uid}", json={"enabled": False}).status_code == 200
    assert alice.get("/api/auth/me").status_code == 401
    assert bob.post("/api/auth/password", json={"current": "only-in-tests", "password": "updated-pass"}).status_code == 200
    assert bob.get("/api/auth/me").status_code == 401
    assert bob.post(login, json={"username": "bob", "password": "updated-pass"}).status_code == 200
    bob_id = bob.get("/api/auth/me").json()["id"]
    assert admin.patch(f"{users}/{bob_id}", json={"password": "reset-in-tests"}).status_code == 200
    assert bob.get("/api/auth/me").status_code == 401
    assert bob.post(login, json={"username": "bob", "password": "reset-in-tests"}).status_code == 200
    database.execute("UPDATE sessions SET expires_at=now()-interval '1 hour' WHERE user_id=%s", (bob_id,))
    assert bob.get("/api/auth/me").status_code == 401
    assert admin.post("/api/auth/logout").status_code == 200
    assert admin.get(users).status_code == 401
