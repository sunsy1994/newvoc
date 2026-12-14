from __future__ import annotations

import psycopg
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.services.asset_library import get_report_asset, list_assets
from app.routers.excel import EXPORT_LIMIT, excel_response, payload_to_dataframe

router = APIRouter()


@router.get("/api/assets/{asset_key}/export")
def export_assets(asset_key: str, q: str | None = None) -> StreamingResponse:
    try:
        payload = list_assets(asset_key, q=q, limit=EXPORT_LIMIT, offset=0, max_limit=EXPORT_LIMIT)
    except KeyError:
        raise HTTPException(status_code=404, detail="Asset not found")
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
    return excel_response(payload_to_dataframe(payload), f"{payload['label']}.xlsx")


@router.get("/api/assets/{asset_key}")
def get_assets(asset_key: str, q: str | None = None, limit: int = 50, offset: int = 0) -> dict:
    try:
        return list_assets(asset_key, q=q, limit=limit, offset=offset)
    except KeyError:
        raise HTTPException(status_code=404, detail="Asset not found")
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/assets/reports/{report_type}/{report_run_id}")
def get_report_asset_api(report_type: str, report_run_id: int) -> dict:
    if report_type not in {"event_report", "competitor_report"} or report_run_id <= 0:
        raise HTTPException(status_code=404, detail="Report not found")
    try:
        report = get_report_asset(report_type, report_run_id)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    return report
