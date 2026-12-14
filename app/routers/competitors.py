from __future__ import annotations

import psycopg
from pydantic import BaseModel
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.services.competitor_library import (
    get_competitor_work_insight,
    get_competitor_options,
    list_competitor_accounts,
    list_competitor_works,
    save_competitor_work_insight,
)
from app.routers.excel import EXPORT_LIMIT, excel_response, payload_to_dataframe

router = APIRouter()


class CompetitorWorkInsightSaveRequest(BaseModel):
    insight_markdown: str = ""
    updated_by: str | None = None


@router.get("/api/competitors/accounts/export")
def export_competitor_accounts(q: str | None = None) -> StreamingResponse:
    try:
        payload = list_competitor_accounts(q=q, limit=EXPORT_LIMIT, offset=0, max_limit=EXPORT_LIMIT)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
    return excel_response(payload_to_dataframe(payload), "竞品账号库.xlsx")


@router.get("/api/competitors/accounts")
def get_competitor_accounts(q: str | None = None, limit: int = 50, offset: int = 0) -> dict:
    try:
        return list_competitor_accounts(q=q, limit=limit, offset=offset)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/competitors/works/export")
def export_competitor_works(
    q: str | None = None,
    brand_name: str | None = None,
    account_name: str | None = None,
    account_type: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> StreamingResponse:
    try:
        payload = list_competitor_works(
            q=q,
            brand_name=brand_name,
            account_name=account_name,
            account_type=account_type,
            start_date=start_date,
            end_date=end_date,
            limit=EXPORT_LIMIT,
            offset=0,
            max_limit=EXPORT_LIMIT,
        )
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
    return excel_response(payload_to_dataframe(payload), "竞品作品库.xlsx")


@router.get("/api/competitors/works")
def get_competitor_works(
    q: str | None = None,
    brand_name: str | None = None,
    account_name: str | None = None,
    account_type: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> dict:
    try:
        return list_competitor_works(
            q=q,
            brand_name=brand_name,
            account_name=account_name,
            account_type=account_type,
            start_date=start_date,
            end_date=end_date,
            limit=limit,
            offset=offset,
        )
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/competitors/works/{work_id}/insight")
def get_competitor_work_insight_api(work_id: str) -> dict:
    try:
        return get_competitor_work_insight(work_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.put("/api/competitors/works/{work_id}/insight")
def save_competitor_work_insight_api(work_id: str, payload: CompetitorWorkInsightSaveRequest) -> dict:
    try:
        return save_competitor_work_insight(work_id, payload.insight_markdown, payload.updated_by)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.delete("/api/competitors/works/{work_id}/insight")
def clear_competitor_work_insight_api(work_id: str) -> dict:
    try:
        return save_competitor_work_insight(work_id, "")
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/competitors/options")
def get_competitor_filter_options() -> dict:
    try:
        return get_competitor_options()
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
