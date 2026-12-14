"""PostgreSQL storage for authenticated users and conversations."""
from getpass import getpass

import psycopg
from argon2 import PasswordHasher
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from app.config import DATABASE_URL, PROJECT_ROOT

hasher = PasswordHasher()


def db():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row, options="-c search_path=ai_workspace")


def initialize():
    with db() as conn:
        conn.execute((PROJECT_ROOT / "schema/ai_workspace.sql").read_text(encoding="utf-8"))
        if conn.execute("SELECT 1 FROM users WHERE role='admin'").fetchone():
            return
        password = getpass("设置首个管理员 admin 的密码（至少 10 位）: ")
        if not 10 <= len(password) <= 128 or password != getpass("再次输入密码: "):
            raise SystemExit("密码长度不符或两次输入不一致。")
        conn.execute("INSERT INTO users(username,display_name,role,password_hash) VALUES ('admin','管理员','admin',%s)",
                     (hasher.hash(password),))


def begin_run(user_id, capability, question, conversation_id=None, *, dashboard=False):
    with db() as conn:
        history = []
        if conversation_id is not None:
            owned = conn.execute("""
                UPDATE conversations SET updated_at=now()
                WHERE id=%s AND user_id=%s AND deleted_at IS NULL RETURNING id
            """, (conversation_id, user_id)).fetchone()
            if not owned:
                raise LookupError("会话不存在")
            history = conn.execute("""
                SELECT m.role,m.content FROM messages m JOIN agent_runs r ON r.id=m.run_id
                WHERE r.conversation_id=%s AND r.user_id=%s AND r.status NOT IN ('running','failed')
                ORDER BY m.id DESC LIMIT 10
            """, (conversation_id, user_id)).fetchall()[::-1]
        elif not dashboard:
            conversation_id = conn.execute(
                "INSERT INTO conversations(user_id,title) VALUES (%s,%s) RETURNING id", (user_id, question[:48])
            ).fetchone()["id"]
        run_id = conn.execute("""
            INSERT INTO agent_runs(user_id,conversation_id,capability) VALUES (%s,%s,%s) RETURNING id
        """, (user_id, conversation_id, capability)).fetchone()["id"]
        conn.execute("INSERT INTO messages(run_id,role,content) VALUES (%s,'user',%s)", (run_id, question))
        return run_id, conversation_id, history


def finish_run(run_id, result, steps, elapsed_ms):
    payload = {k: result[k] for k in ("summary", "event_id", "suggested_questions", "insight_result",
                                     "generated_at", "prompt_version", "retryable") if k in result}
    report_id = (result.get("report_asset") or {}).get("report_run_id")
    if report_id:
        payload["report_asset"] = {"report_run_id": str(report_id)}
    with db() as conn:
        conn.execute("""
            UPDATE agent_runs SET status=%s,steps=%s,elapsed_ms=%s,report_id=%s WHERE id=%s
        """, (result.get("status") or "completed", Jsonb(steps), elapsed_ms, report_id, run_id))
        conn.execute("""
            INSERT INTO messages(run_id,role,content,payload) VALUES (%s,'assistant',%s,%s)
        """, (run_id, result.get("answer") or "", Jsonb(payload)))


if __name__ == "__main__":
    initialize()
    print("AI 工作空间已初始化。")
