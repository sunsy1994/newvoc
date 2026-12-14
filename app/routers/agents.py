from __future__ import annotations

from typing import Literal

import httpx
import psycopg
from pydantic import BaseModel, Field
from fastapi import APIRouter, HTTPException, Request

from app.agents.core import AgentCapability, AgentCapabilityUnavailableError, dispatch_agent
from app.services.agent_error_log import AgentErrorLog

router = APIRouter()


class DataQuestionHistoryItem(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class DataQuestionAgentRunRequest(BaseModel):
    question: str
    event_id: str | None = None
    history: list[DataQuestionHistoryItem] = Field(default_factory=list)


class AgentRunRequest(BaseModel):
    capability: AgentCapability
    message: str = Field(min_length=1)
    event_id: str | None = None
    history: list[DataQuestionHistoryItem] = Field(default_factory=list)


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


@router.post("/api/agents/run")
def run_agent_api(payload: AgentRunRequest, request: Request) -> dict:
    return execute_agent_request(
        payload.capability,
        payload.message,
        None if payload.capability == "competitor_report" else payload.event_id,
        payload.history,
        get_agent_error_log(request),
    )


@router.post("/api/agents/data-question/run")
def run_data_question_agent_api(payload: DataQuestionAgentRunRequest, request: Request) -> dict:
    return execute_agent_request(
        "data_question",
        payload.question,
        payload.event_id,
        payload.history,
        get_agent_error_log(request),
    )


@router.get("/api/system/agent-error-questions")
def get_agent_error_questions(request: Request, limit: int = 100) -> dict:
    return get_agent_error_log(request).list(limit=limit)
