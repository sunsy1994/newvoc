import json

import pytest
from fastapi.testclient import TestClient

from app.agents.data_question import parser, tools
from app.main import create_app


@pytest.mark.parametrize("mode", ["answer", "clarify", "fail"])
def test_question_progress_tracks_actual_nodes(admin_session, mode, tmp_path, monkeypatch):
    decisions = iter([{"action": "list_events", "needs_clarification": mode == "clarify",
                       "clarification_question": "哪个事件？"}, {"answer": "结果"}])
    monkeypatch.setattr(parser, "call_configured_llm", lambda prompt: next(decisions))

    def query(state):
        if mode == "fail":
            raise ValueError("private detail")
        return {"events": [{"event_name": "private detail"}]}

    monkeypatch.setattr(tools, "execute_tool", query)
    with TestClient(create_app(tasks_dir=tmp_path / "tasks")) as client:
        response = client.post("/api/agents/data-question/run", json={"question": "有哪些事件？"},
                               headers={"Accept": "application/x-ndjson"})
    assert response.headers["content-type"].startswith("application/x-ndjson")
    assert "private detail" not in response.text
    *updates, final = [json.loads(line) for line in response.iter_lines()]
    nodes = ["understand", "validate", "clarify" if mode == "clarify" else "execute_tool"]
    if mode == "answer":
        nodes.append("compose")
    assert [event["node"] for event in updates if event["status"] == "running"] == nodes
    assert len(updates) == len(nodes) * 2
    assert final["type"] == "result"
    assert final["elapsed_ms"] >= 0
    if mode == "answer":
        assert updates[5]["tool"] == "list_events"
        assert "1" in updates[5]["detail"]
        assert final["result"]["answer"] == "结果"
    elif mode == "clarify":
        assert final["result"]["status"] == "needs_clarification"
    else:
        assert updates[-1]["status"] == "failed"
        assert final["result"]["status"] == "failed"


def test_qa_progress_keeps_both_tool_rounds(admin_session, tmp_path, monkeypatch):
    from app.agents.qa import parser as qa_parser, tools as qa_tools

    monkeypatch.setattr(qa_tools, "resolve_event_context", lambda **kwargs: {"event_id": "demo"})
    monkeypatch.setattr(qa_parser, "decide", lambda state: {"tool_name": "get_market_story"})
    monkeypatch.setattr(qa_tools, "execute_qa_tool", lambda *args: {"evidence": [{"text": "private"}]})
    monkeypatch.setattr(qa_parser, "revise", lambda state: {"answer": "完成", "sufficient": state["round_count"] == 2})
    with TestClient(create_app(tasks_dir=tmp_path / "tasks")) as client:
        response = client.post(
            "/api/agents/run",
            json={"capability": "qa", "message": "市场表现如何？", "event_id": "demo"},
            headers={"Accept": "application/x-ndjson"},
        )
    *updates, final = [json.loads(line) for line in response.iter_lines()]
    assert "private" not in response.text
    assert [step["node"] for step in updates if step["status"] == "done"] == [
        "initialize", "decide", "execute_tool", "revise", "decide", "execute_tool", "revise", "finalize",
    ]
    assert final["result"]["react_rounds"] == 2
