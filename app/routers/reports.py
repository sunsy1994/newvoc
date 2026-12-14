from __future__ import annotations

import json
from time import monotonic

import httpx
import psycopg
from fastapi import APIRouter, HTTPException, Request
from fastapi.encoders import jsonable_encoder

from app.services import workspace
from app.services.report_agent import (
    get_latest_market_report_agent_result,
    get_latest_product_report_agent_result,
    get_latest_sales_report_agent_result,
    run_market_report_agent,
    run_product_report_agent,
    run_sales_report_agent,
)

router = APIRouter()


def dashboard_run(request, event_id, capability, runner):
    run_id, _, _ = workspace.begin_run(request.state.user["id"], capability, event_id, dashboard=True)
    start = monotonic()
    record = {"status": "failed", "answer": "生成失败"}
    try:
        result = runner(event_id)
        record = {"status": "completed", "answer": json.dumps(jsonable_encoder(result.get("summary")), ensure_ascii=False)}
        if request.state.user["role"] != "admin":
            result.pop("rendered_prompt", None)
        return result
    finally:
        workspace.finish_run(run_id, record, [], round((monotonic() - start) * 1000))


@router.post("/api/voc/events/{event_id}/market/report-agent/run")
def run_market_report_agent_api(event_id: str, request: Request) -> dict:
    try:
        return dashboard_run(request, event_id, "market_report", run_market_report_agent)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="AI市场摘要调用超时，请检查模型服务或稍后重试。")
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"AI市场摘要服务返回异常：{exc.response.status_code} {exc.response.text[:300]}")
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"AI市场摘要服务调用失败：{exc}")
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/voc/events/{event_id}/market/report-agent/latest")
def get_latest_market_report_agent_api(event_id: str, request: Request) -> dict:
    try:
        latest = get_latest_market_report_agent_result(event_id)
        if latest is None:
            raise HTTPException(status_code=404, detail="No cached market report found.")
        if request.state.user["role"] != "admin":
            latest.pop("rendered_prompt", None)
        return latest
    except HTTPException:
        raise
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.post("/api/voc/events/{event_id}/product/report-agent/run")
def run_product_report_agent_api(event_id: str, request: Request) -> dict:
    try:
        return dashboard_run(request, event_id, "product_report", run_product_report_agent)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="AI product report request timed out.")
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"AI product report service returned error: {exc.response.status_code} {exc.response.text[:300]}")
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"AI product report request failed: {exc}")
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/voc/events/{event_id}/product/report-agent/latest")
def get_latest_product_report_agent_api(event_id: str, request: Request) -> dict:
    try:
        latest = get_latest_product_report_agent_result(event_id)
        if latest is None:
            raise HTTPException(status_code=404, detail="No cached product report found.")
        if request.state.user["role"] != "admin":
            latest.pop("rendered_prompt", None)
        return latest
    except HTTPException:
        raise
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.post("/api/voc/events/{event_id}/sales/report-agent/run")
def run_sales_report_agent_api(event_id: str, request: Request) -> dict:
    try:
        return dashboard_run(request, event_id, "sales_report", run_sales_report_agent)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="AI sales report request timed out.")
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"AI sales report service returned error: {exc.response.status_code} {exc.response.text[:300]}")
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"AI sales report request failed: {exc}")
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/voc/events/{event_id}/sales/report-agent/latest")
def get_latest_sales_report_agent_api(event_id: str, request: Request) -> dict:
    try:
        latest = get_latest_sales_report_agent_result(event_id)
        if latest is None:
            raise HTTPException(status_code=404, detail="No cached sales report found.")
        if request.state.user["role"] != "admin":
            latest.pop("rendered_prompt", None)
        return latest
    except HTTPException:
        raise
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
