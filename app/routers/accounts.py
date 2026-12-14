import hashlib
import os
import secrets

from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from psycopg.errors import UniqueViolation
from pydantic import BaseModel, Field

from app.services import workspace

public = APIRouter()
router = APIRouter()
COOKIE = "autovoc_session"
FIELDS = "id,username,display_name,department,role,enabled,last_login"


class Credentials(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


class NewUser(Credentials):
    password: str = Field(min_length=10, max_length=128)
    display_name: str = Field(max_length=64)
    department: str = Field(default="", max_length=64)


class UserChange(BaseModel):
    password: str | None = Field(default=None, min_length=10, max_length=128)
    enabled: bool | None = None
    display_name: str | None = Field(default=None, min_length=1, max_length=64)
    department: str | None = Field(default=None, max_length=64)


class PasswordChange(BaseModel):
    current: str = Field(max_length=128)
    password: str = Field(min_length=10, max_length=128)


def digest(token: str):
    return hashlib.sha256(token.encode()).hexdigest()


def resolve_user(token: str | None) -> dict:
    if token:
        with workspace.db() as conn:
            row = conn.execute(f"""
                SELECT {FIELDS} FROM users
                WHERE enabled AND id=(SELECT user_id FROM sessions WHERE token_hash=%s AND expires_at>now())
            """, (digest(token),)).fetchone()
        if row:
            return row
    raise HTTPException(401, "请重新登录")


def user(request: Request) -> dict:
    request.state.user = resolve_user(request.cookies.get(COOKIE))
    return request.state.user


def admin(account=Depends(user)):
    if account["role"] != "admin":
        raise HTTPException(403, "需要管理员权限")
    return account


def matches(encoded, password):
    try:
        return workspace.hasher.verify(encoded, password)
    except VerifyMismatchError:
        return False


@public.post("/api/auth/login")
def login(body: Credentials, request: Request, response: Response):
    name = body.username.strip().lower()
    with workspace.db() as conn:
        row = conn.execute(f"""
            SELECT {FIELDS},password_hash FROM users WHERE username=%s AND enabled
            AND (locked_until IS NULL OR locked_until<=now()) FOR UPDATE
        """, (name,)).fetchone()
        if row and matches(row.pop("password_hash"), body.password):
            token = secrets.token_urlsafe(32)
            conn.execute("DELETE FROM sessions WHERE expires_at<=now() OR token_hash=%s",
                         (digest(request.cookies.get(COOKIE, "")),))
            conn.execute("INSERT INTO sessions VALUES (%s,%s,now()+interval '12 hours')", (digest(token), row["id"]))
            conn.execute("UPDATE users SET last_login=now(),failed_attempts=0,locked_until=NULL WHERE id=%s", (row["id"],))
            response.set_cookie(COOKIE, token, httponly=True, samesite="lax", max_age=43200,
                                secure=request.url.scheme == "https" or os.getenv("AUTOVOC_SECURE_COOKIE") == "1")
            return row
        if row:
            conn.execute("""
                UPDATE users SET failed_attempts=(failed_attempts+1) %% 5,
                locked_until=CASE WHEN failed_attempts>=4 THEN now()+interval '5 minutes' END WHERE id=%s
            """, (row["id"],))
    raise HTTPException(401, "账号或密码错误、已停用或暂时锁定")


@public.post("/api/auth/logout")
def logout(request: Request, response: Response):
    with workspace.db() as conn:
        conn.execute("DELETE FROM sessions WHERE token_hash=%s", (digest(request.cookies.get(COOKIE, "")),))
    response.delete_cookie(COOKIE)
    return {"ok": True}


@router.get("/api/auth/me")
def me(account=Depends(user)):
    return account


@router.post("/api/auth/password")
def change_password(body: PasswordChange, response: Response, account=Depends(user)):
    with workspace.db() as conn:
        row = conn.execute("SELECT password_hash FROM users WHERE id=%s FOR UPDATE", (account["id"],)).fetchone()
        if not matches(row["password_hash"], body.current):
            raise HTTPException(400, "当前密码错误")
        conn.execute("UPDATE users SET password_hash=%s WHERE id=%s", (workspace.hasher.hash(body.password), account["id"]))
        conn.execute("DELETE FROM sessions WHERE user_id=%s", (account["id"],))
    response.delete_cookie(COOKIE)
    return {"ok": True}


@router.get("/api/admin/users", dependencies=[Depends(admin)])
def users():
    with workspace.db() as conn:
        return conn.execute(f"SELECT {FIELDS} FROM users ORDER BY id").fetchall()


@router.post("/api/admin/users", dependencies=[Depends(admin)])
def create_user(body: NewUser):
    name = body.username.strip().lower()
    if not name or not body.display_name.strip():
        raise HTTPException(400, "请填写用户名和姓名")
    try:
        with workspace.db() as conn:
            return conn.execute(f"""
                INSERT INTO users(username,display_name,department,password_hash) VALUES (%s,%s,%s,%s)
                RETURNING {FIELDS}
            """, (name, body.display_name.strip(), body.department.strip(), workspace.hasher.hash(body.password))).fetchone()
    except UniqueViolation:
        raise HTTPException(409, "用户名已存在")


@router.patch("/api/admin/users/{uid}", dependencies=[Depends(admin)])
def modify_user(uid: int, body: UserChange):
    encoded = workspace.hasher.hash(body.password) if body.password else None
    with workspace.db() as conn:
        row = conn.execute(f"""
            UPDATE users SET display_name=coalesce(%s,display_name),department=coalesce(%s,department),
                enabled=coalesce(%s,enabled),password_hash=coalesce(%s,password_hash),
                failed_attempts=0,locked_until=NULL
            WHERE id=%s AND role='user' RETURNING {FIELDS}
        """, (body.display_name, body.department, body.enabled, encoded, uid)).fetchone()
        if not row:
            raise HTTPException(404, "未找到可管理的普通账号")
        if encoded or not row["enabled"]:
            conn.execute("DELETE FROM sessions WHERE user_id=%s", (uid,))
        return row
