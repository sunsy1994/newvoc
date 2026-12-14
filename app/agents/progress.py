"""Request-local progress events. Never publish raw graph state or tool arguments."""
from contextvars import ContextVar
from functools import wraps
from time import monotonic
from typing import Callable

from langgraph.graph import StateGraph

progress_sink: ContextVar[Callable[[dict], None] | None] = ContextVar("progress_sink", default=None)

TOOLS = {
    "list_events": "查询事件列表",
    "resolve_event": "匹配事件名称",
    "get_event_metric": "查询事件指标",
    "rank_events": "计算事件排名",
    "get_market_story": "查询市场表现",
    "get_product_story": "查询产品反馈",
    "get_sales_story": "查询销售线索",
    "get_discussion_evidence": "检索评论证据",
}


def tool_summary(state: dict) -> str:
    observations = state.get("observations") or []
    if observations:
        evidence = observations[-1].get("evidence") or []
        return f"获取 {len(evidence)} 条证据" if evidence else ""
    result = state.get("tool_result") or {}
    for key in ("events", "ranking"):
        if isinstance(result.get(key), list):
            return f"返回 {len(result[key])} 个事件"
    return ""


def add_step(graph: StateGraph, name: str, node: Callable, label: str) -> None:
    @wraps(node)
    def tracked(state):
        send = progress_sink.get()
        if send is None:
            return node(state)
        event = {"type": "step", "node": name, "label": label}
        if name == "execute_tool" and state.get("action") in TOOLS:
            event.update(tool=state["action"], label=TOOLS[state["action"]])
        start = monotonic()
        send({**event, "status": "running"})
        try:
            result = node(state)
        except Exception:
            send({**event, "status": "failed", "elapsed_ms": round((monotonic() - start) * 1000)})
            raise
        if name == "execute_tool":
            event["detail"] = tool_summary(result)
        send({**event, "status": "done", "elapsed_ms": round((monotonic() - start) * 1000)})
        return result

    graph.add_node(name, tracked)
