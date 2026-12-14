from __future__ import annotations

from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.responses import FileResponse, JSONResponse

from app.config import ETL_SCRIPT_PATH, SCRIPT_BACKUP_DIR, TASKS_DIR
from app.routers import accounts, agents, assets, competitors, conversations, events, profiles, reports, system, tasks
from app.services.agent_error_log import AgentErrorLog
from app.services.script_manager import ScriptManager
from app.services.task_store import TaskStore


def same_site(request: Request):
    if request.method not in {"GET", "HEAD"} and request.headers.get("sec-fetch-site") == "cross-site":
        raise HTTPException(403, "不允许跨站操作")


def create_app(
    tasks_dir: Path | None = None,
    script_path: Path | None = None,
    script_backup_dir: Path | None = None,
) -> FastAPI:
    app = FastAPI(title="AutoVOC Task Workbench", dependencies=[Depends(same_site)])
    resolved_tasks_dir = tasks_dir or TASKS_DIR
    app.state.task_store = TaskStore(resolved_tasks_dir)
    app.state.script_manager = ScriptManager(script_path or ETL_SCRIPT_PATH, script_backup_dir or SCRIPT_BACKUP_DIR)
    app.state.agent_error_log = AgentErrorLog(resolved_tasks_dir.parent / "agent_error_questions.jsonl")
    app.include_router(accounts.public)
    for module in (accounts, agents, conversations, events, reports):
        app.include_router(module.router, dependencies=[Depends(accounts.user)])
    for module in (assets, competitors, profiles, system, tasks):
        app.include_router(module.router, dependencies=[Depends(accounts.admin)])

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, exc):
        if request.url.path.startswith(("/api/auth/", "/api/admin/users")):
            return JSONResponse({"detail": "账号信息不完整，密码须为 10 至 128 位"}, status_code=422)
        return await request_validation_exception_handler(request, exc)

    static_dir = Path(__file__).resolve().parent / "static"

    @app.get("/static/{filename}", include_in_schema=False, dependencies=[Depends(accounts.admin)])
    def static_file(filename: str):
        if filename not in {"app.js", "styles.css", "index.html"}:
            raise HTTPException(404)
        return FileResponse(static_dir / filename)

    @app.get("/", include_in_schema=False, dependencies=[Depends(accounts.admin)])
    def home() -> FileResponse:
        return FileResponse(static_dir / "index.html")

    return app


app = create_app()
