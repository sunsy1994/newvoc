from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from app.routers.accounts import admin, user
from app.services import workspace
from app.services.asset_library import get_report_asset

router = APIRouter()


class Rename(BaseModel):
    title: str = Field(min_length=1, max_length=100)


def require_row(row):
    if not row:
        raise HTTPException(404, "记录不存在")
    return row


@router.get("/api/conversations")
def conversations(account=Depends(user)):
    with workspace.db() as conn:
        return conn.execute("""
            SELECT id,title,updated_at FROM conversations
            WHERE user_id=%s AND deleted_at IS NULL ORDER BY updated_at DESC,id DESC
        """, (account["id"],)).fetchall()


@router.get("/api/conversations/{cid}")
def messages(cid: int, account=Depends(user)):
    with workspace.db() as conn:
        require_row(conn.execute("""
            SELECT id FROM conversations WHERE user_id=%s AND id=%s AND deleted_at IS NULL
        """, (account["id"], cid)).fetchone())
        return conn.execute("""
            SELECT m.id,m.role,m.content,m.payload,r.capability,r.status,r.steps,r.elapsed_ms
            FROM messages m JOIN agent_runs r ON r.id=m.run_id
            WHERE r.user_id=%s AND r.conversation_id=%s ORDER BY r.id,m.id
        """, (account["id"], cid)).fetchall()


@router.patch("/api/conversations/{cid}")
def rename(cid: int, body: Rename, account=Depends(user)):
    if not body.title.strip():
        raise HTTPException(400, "标题不能为空")
    with workspace.db() as conn:
        return require_row(conn.execute("""
            UPDATE conversations SET title=%s WHERE id=%s AND user_id=%s AND deleted_at IS NULL RETURNING id
        """, (body.title.strip(), cid, account["id"])).fetchone())


@router.delete("/api/conversations/{cid}")
def remove(cid: int, account=Depends(user)):
    with workspace.db() as conn:
        return require_row(conn.execute("""
            UPDATE conversations SET deleted_at=now() WHERE id=%s AND user_id=%s AND deleted_at IS NULL RETURNING id
        """, (cid, account["id"])).fetchone())


@router.get("/api/my-reports/{rid}")
def my_report(rid: int, account=Depends(user)):
    with workspace.db() as conn:
        require_row(conn.execute("""
            SELECT r.id FROM agent_runs r JOIN conversations c ON c.id=r.conversation_id
            WHERE r.user_id=%s AND r.capability='competitor_report' AND r.report_id=%s AND c.deleted_at IS NULL
        """, (account["id"], rid)).fetchone())
    report = require_row(get_report_asset("competitor_report", rid))
    return HTMLResponse(report["html"], headers={"Content-Security-Policy": "sandbox allow-scripts; default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:"})


@router.get("/api/admin/runs", dependencies=[Depends(admin)])
def usage(q: str = "", capability: str = "", status: str = "", start: date | None = None,
          end: date | None = None, offset: int = Query(0, ge=0)):
    where = """
        FROM agent_runs r JOIN users u ON u.id=r.user_id
        WHERE concat_ws(' ',u.username,u.display_name,u.department) ILIKE %s
        AND (%s='' OR r.capability=%s) AND (%s='' OR r.status=%s)
        AND (%s::date IS NULL OR r.started_at >= (%s::date::timestamp AT TIME ZONE 'Asia/Shanghai'))
        AND (%s::date IS NULL OR r.started_at < ((%s::date+1)::timestamp AT TIME ZONE 'Asia/Shanghai'))
    """
    args = (f"%{q}%", capability, capability, status, status, start, start, end, end)
    with workspace.db() as conn:
        totals = conn.execute("""
            SELECT count(*) AS total,count(DISTINCT user_id) AS people,
                   count(*) FILTER (WHERE status='failed') AS failed,round(avg(elapsed_ms)) AS avg_ms
        """ + where, args).fetchone()
        groups = conn.execute("SELECT capability,count(*) AS total " + where +
                              " GROUP BY capability ORDER BY total DESC", args).fetchall()
        rows = conn.execute("""
            SELECT r.id,r.started_at,r.capability,r.status,r.elapsed_ms,u.username,u.display_name,u.department,
                (SELECT content FROM messages WHERE run_id=r.id AND role='user') AS question
        """ + where + " ORDER BY r.id DESC LIMIT 20 OFFSET %s", (*args, offset)).fetchall()
    return {**totals, "groups": groups, "rows": rows}


@router.get("/api/admin/runs/{rid}", dependencies=[Depends(admin)])
def detail(rid: int):
    with workspace.db() as conn:
        return require_row(conn.execute("""
            SELECT r.steps, m.content AS answer FROM agent_runs r
            LEFT JOIN messages m ON m.run_id=r.id AND m.role='assistant' WHERE r.id=%s
        """, (rid,)).fetchone())
