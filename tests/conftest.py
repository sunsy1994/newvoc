import pytest


@pytest.fixture
def admin_session(monkeypatch):
    """Keep the existing service/route tests independent of a running PostgreSQL instance."""
    monkeypatch.setattr("app.routers.accounts.resolve_user", lambda token: {"id": 1, "role": "admin"})
    monkeypatch.setattr("app.services.workspace.begin_run", lambda *args, **kwargs: (1, 1, []))
    monkeypatch.setattr("app.services.workspace.finish_run", lambda *args: None)
