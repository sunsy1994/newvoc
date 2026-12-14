from __future__ import annotations

import asyncio
from time import monotonic
from typing import Literal

import httpx
import psycopg
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse, StreamingResponse

from app.agents.progress import progress_sink
from app.agents.core import AgentCapability, AgentCapabilityUnavailableError, dispatch_agent
from app.routers.accounts import admin
from app.services import workspace
from app.services.agent_error_log import AgentErrorLog

router = APIRouter()


class DataQuestionHistoryItem(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class DataQuestionAgentRunRequest(BaseModel):
    question: str
    event_id: str | None = None
    history: list[DataQuestionHistoryItem] = Field(default_factory=list)
    conversation_id: int | None = Field(default=None, gt=0)


class AgentRunRequest(BaseModel):
    capability: AgentCapability
    message: str = Field(min_length=1)
    event_id: str | None = None
    history: list[DataQuestionHistoryItem] = Field(default_factory=list)
    conversation_id: int | None = Field(default=None, gt=0)


def get_agent_error_log(request: Request) -> AgentErrorLog:
    return request.app.state.agent_error_log


def has_insufficient_data_support(question: str, answer: object) -> bool:
    if not isinstance(answer, str):
        return False
    insufficient_terms = (
        "缺少",
        "没有提供",
        "未提供",
        "无法直接获取",
        "无法获得",
        "无法直接评估",
        "无法判断",
        "无法评估",
        "当前没有数据支撑",
    )
    data_terms = ("数据", "画像", "证据", "信息", "样本")
    if any(term in answer for term in insufficient_terms) and any(term in answer for term in data_terms):
        return True
    profile_overlap_question = "KOL" in question and "粉丝画像" in question and "目标用户" in question
    return profile_overlap_question and "无法" in answer and ("粉丝" in answer or "画像" in answer)


def execute_agent_request(
    capability: AgentCapability,
    message: str,
    event_id: str | None,
    history_items: list[DataQuestionHistoryItem],
    error_log: AgentErrorLog | None = None,
    *,
    streaming: bool = False,
) -> dict:
    history = [item.model_dump() for item in history_items[-10:]]

    def fallback_response(error_reason: str) -> dict:
        if error_log:
            error_log.append(
                capability=str(capability),
                question=message,
                error_reason=error_reason,
                history=history,
            )
        if streaming and capability != "competitor_report":
            return {"status": "failed", "retryable": True, "answer": "本次执行未完成，请重试。"}
        if capability == "competitor_report":
            return {
                "status": "failed",
                "retryable": True,
                "answer": "竞品动态报告生成失败，请重试。",
                "report_type": "competitor_report",
                "brand_name": "",
                "time_scope": {},
                "scope_notice": [],
                "report_asset": None,
            }
        return {
            "status": "answered",
            "answer": "当前没有数据支撑，暂时无法反馈当前问题。这个问题已记录到系统管理的异常问题记录中，后续可用于补充数据或能力。",
            "suggested_questions": [],
            "requires_clarification": False,
            "event_name": "未确定",
            "time_scope": {},
            "data_scope": "当前可用数据不足",
            "react_rounds": 0,
        }

    try:
        result = dispatch_agent(capability, message, event_id=event_id, history=history)
        if error_log and has_insufficient_data_support(message, result.get("answer")):
            error_log.append(
                capability=str(capability),
                question=message,
                error_reason="insufficient data support",
                history=history,
            )
        return result
    except AgentCapabilityUnavailableError as exc:
        raise HTTPException(status_code=501, detail=str(exc))
    except ValueError as exc:
        return fallback_response(str(exc))
    except httpx.HTTPError as exc:
        return fallback_response(f"AI service request failed: {exc}")
    except psycopg.Error as exc:
        return fallback_response(f"PostgreSQL connection/query failed: {exc}")
    except Exception as exc:
        return fallback_response(str(exc))


def agent_response(
    request: Request,
    capability: AgentCapability,
    message: str,
    event_id: str | None,
    history: list[DataQuestionHistoryItem],
    conversation_id: int | None,
) -> dict | StreamingResponse:
    try:
        run_id, cid, previous = workspace.begin_run(request.state.user["id"], capability, message, conversation_id)
    except LookupError:
        raise HTTPException(404, "会话不存在")
    if conversation_id is not None:
        history = [DataQuestionHistoryItem(**item) for item in previous]
    start = monotonic()
    streaming = "application/x-ndjson" in request.headers.get("accept", "")

    def execute(send):
        steps = []

        def record(event):
            if event["status"] != "running":
                steps.append(event)
            if streaming:
                send(event)

        token = progress_sink.set(record)
        try:
            result = jsonable_encoder(execute_agent_request(
                capability, message, event_id, history, get_agent_error_log(request), streaming=streaming
            ))
        except Exception:
            workspace.finish_run(run_id, {"status": "failed", "answer": "执行失败"}, steps, round((monotonic() - start) * 1000))
            raise
        finally:
            progress_sink.reset(token)
        elapsed = round((monotonic() - start) * 1000)
        if request.state.user["role"] != "admin":
            result.pop("rendered_prompt", None)
        workspace.finish_run(run_id, result, steps, elapsed)
        result["conversation_id"] = cid
        return {"type": "result", "result": result, "elapsed_ms": elapsed}

    if not streaming:
        return execute(None)["result"]

    async def stream():
        loop = asyncio.get_running_loop()
        queue = asyncio.Queue()

        def run():
            def send(event):
                loop.call_soon_threadsafe(queue.put_nowait, event)

            try:
                send(execute(send))
            except Exception:
                send({"type": "error"})

        worker = asyncio.create_task(asyncio.to_thread(run))
        try:
            while True:
                event = await queue.get()
                yield JSONResponse(event).body + b"\n"
                if event["type"] != "step":
                    break
        finally:
            worker.cancel()

    return StreamingResponse(
        stream(),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-store, no-transform", "X-Accel-Buffering": "no"},
    )


@router.post("/api/agents/run", response_model=dict)
def run_agent_api(payload: AgentRunRequest, request: Request) -> dict | StreamingResponse:
    event_id = None if payload.capability == "competitor_report" else payload.event_id
    return agent_response(request, payload.capability, payload.message, event_id, payload.history, payload.conversation_id)


@router.post("/api/agents/data-question/run", response_model=dict)
def run_data_question_agent_api(payload: DataQuestionAgentRunRequest, request: Request) -> dict | StreamingResponse:
    return agent_response(request, "data_question", payload.question, payload.event_id, payload.history, payload.conversation_id)


@router.get("/api/system/agent-error-questions", dependencies=[Depends(admin)])
def get_agent_error_questions(request: Request, limit: int = 100) -> dict:
    return get_agent_error_log(request).list(limit=limit)
