from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from typing import Annotated

import httpx
import psycopg
from pydantic import BaseModel
from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from app.config import PROJECT_ROOT
from app.services.comment_user_ai_flow import build_comment_user_ai_flow
from app.services.comment_user_ai_profile import DEFAULT_PROMPT_FILE, run_comment_user_ai_profile
from app.services.profile_library import (
    export_comment_user_profile_samples,
    export_kol_profile_samples,
    get_comment_user_profile_batches,
    get_kol_profile_batches,
    list_comment_user_profiles,
    list_kol_profiles,
    load_comment_user_profiles,
    load_kol_profiles,
)
from app.routers.excel import excel_response

router = APIRouter()


class CommentUserAiProfileRunRequest(BaseModel):
    profile_batch: str = "ai_profile"
    prompt_version: str = "comment_user_profile_v1"
    prompt_file: str | None = None


def save_temp_upload(upload_file: UploadFile) -> Path:
    suffix = Path(upload_file.filename or "").suffix.lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix or ".xlsx") as temp_file:
        shutil.copyfileobj(upload_file.file, temp_file)
        return Path(temp_file.name)


def resolve_project_prompt_path(prompt_file: str | None) -> Path:
    if not prompt_file:
        return DEFAULT_PROMPT_FILE
    prompt_path = (PROJECT_ROOT / prompt_file).resolve()
    project_root = PROJECT_ROOT.resolve()
    if not prompt_path.is_relative_to(project_root):
        raise ValueError("prompt_file must stay inside project root")
    return prompt_path


@router.get("/api/profiles/kols/samples/export")
def export_kol_samples(days: int = 7) -> StreamingResponse:
    try:
        dataframe = export_kol_profile_samples(days=days)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
    return excel_response(dataframe, f"KOL近{days}日发帖样本.xlsx")


@router.post("/api/profiles/kols/upload")
def upload_kol_profiles(profile_file: Annotated[UploadFile, File()]) -> dict:
    temp_path = save_temp_upload(profile_file)
    try:
        return load_kol_profiles(temp_path, source_file_name=profile_file.filename or "kol_profile.xlsx")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="AI画像调用超时，请调大 PROFILE_AI_TIMEOUT_SECONDS 或稍后重试。")
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"AI画像服务返回异常：{exc.response.status_code} {exc.response.text[:300]}")
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"AI画像服务调用失败：{exc}")
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
    finally:
        temp_path.unlink(missing_ok=True)


@router.get("/api/profiles/kols")
def get_kol_profiles(q: str | None = None, profile_batch: str | None = None, limit: int = 50, offset: int = 0) -> dict:
    try:
        return list_kol_profiles(q=q, profile_batch=profile_batch, limit=limit, offset=offset)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/profiles/kols/batches")
def get_kol_batches() -> dict:
    try:
        return {"batches": get_kol_profile_batches()}
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/profiles/comment-users/samples/export")
def export_comment_user_samples() -> StreamingResponse:
    try:
        dataframe = export_comment_user_profile_samples()
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
    return excel_response(dataframe, "评论用户画像样本.xlsx")


@router.post("/api/profiles/comment-users/upload")
def upload_comment_user_profiles(profile_file: Annotated[UploadFile, File()]) -> dict:
    temp_path = save_temp_upload(profile_file)
    try:
        return load_comment_user_profiles(temp_path, source_file_name=profile_file.filename or "comment_user_profile.xlsx")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="AI画像调用超时，请调大 PROFILE_AI_TIMEOUT_SECONDS 或稍后重试。")
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"AI画像服务返回异常：{exc.response.status_code} {exc.response.text[:300]}")
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"AI画像服务调用失败：{exc}")
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
    finally:
        temp_path.unlink(missing_ok=True)


@router.post("/api/profiles/comment-users/{comment_user_id}/ai-run")
def run_comment_user_ai_profile_api(comment_user_id: str, payload: CommentUserAiProfileRunRequest) -> dict:
    try:
        return run_comment_user_ai_profile(
            comment_user_id,
            profile_batch=payload.profile_batch,
            prompt_version=payload.prompt_version,
            prompt_path=resolve_project_prompt_path(payload.prompt_file) if payload.prompt_file else None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="AI画像调用超时，请调大 PROFILE_AI_TIMEOUT_SECONDS 或稍后重试。")
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"AI画像服务返回异常：{exc.response.status_code} {exc.response.text[:300]}")
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"AI画像服务调用失败：{exc}")
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/profiles/comment-users/ai-flow")
def get_comment_user_ai_profile_flow_api() -> dict:
    try:
        return build_comment_user_ai_flow()
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/profiles/comment-users")
def get_comment_user_profiles(
    q: str | None = None,
    profile_batch: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> dict:
    try:
        return list_comment_user_profiles(q=q, profile_batch=profile_batch, limit=limit, offset=offset)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/profiles/comment-users/batches")
def get_comment_user_batches() -> dict:
    try:
        return {"batches": get_comment_user_profile_batches()}
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
