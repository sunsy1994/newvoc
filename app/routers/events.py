from __future__ import annotations

import psycopg
from fastapi import APIRouter, HTTPException

from app.services.event_voc_insights import (
    get_voc_author_detail,
    get_voc_event_discussion_point_comments,
    get_voc_event_comment_user_insight_profile,
    get_voc_event_content_detail,
    get_voc_event_detail,
    get_voc_event_market_dashboard,
    get_voc_event_product_dashboard,
    get_voc_event_sales_dashboard,
    list_voc_events,
)
from app.services.emoji_dictionary import list_emoji_mappings
from app.services.home_dashboard import get_auto_voc_home

router = APIRouter()


@router.get("/api/auto-voc/home")
def get_auto_voc_home_api(days: int = 30) -> dict:
    try:
        return get_auto_voc_home(days=days)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/voc/events")
def get_voc_events(q: str | None = None, limit: int = 20) -> dict:
    try:
        return list_voc_events(q=q, limit=limit)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/voc/events/{event_id}/market-dashboard")
def get_voc_event_market_dashboard_api(event_id: str) -> dict:
    try:
        payload = get_voc_event_market_dashboard(event_id)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
    if not payload.get("event"):
        raise HTTPException(status_code=404, detail="Event not found")
    return payload


@router.get("/api/voc/events/{event_id}/product-dashboard")
def get_voc_event_product_dashboard_api(event_id: str) -> dict:
    try:
        payload = get_voc_event_product_dashboard(event_id)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
    if not payload.get("event"):
        raise HTTPException(status_code=404, detail="Event not found")
    return payload


@router.get("/api/voc/events/{event_id}/sales-dashboard")
def get_voc_event_sales_dashboard_api(event_id: str) -> dict:
    try:
        payload = get_voc_event_sales_dashboard(event_id)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
    if not payload.get("event"):
        raise HTTPException(status_code=404, detail="Event not found")
    return payload


@router.get("/api/voc/events/{event_id}/contents/{content_id}/detail")
def get_voc_event_content_detail_api(
    event_id: str,
    content_id: str,
    sort: str = "interaction",
    limit: int = 10,
    offset: int = 0,
) -> dict:
    try:
        payload = get_voc_event_content_detail(event_id, content_id, sort=sort, limit=limit, offset=offset)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
    if not payload.get("content"):
        raise HTTPException(status_code=404, detail="Content not found")
    return payload


@router.get("/api/voc/events/{event_id}/discussion-points/{aspect}/comments")
def get_voc_event_discussion_point_comments_api(
    event_id: str,
    aspect: str,
    limit: int = 20,
    offset: int = 0,
) -> dict:
    try:
        return get_voc_event_discussion_point_comments(event_id, aspect, limit=limit, offset=offset)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/voc/events/{event_id}/comment-users/{comment_user_id}/insight-profile")
def get_voc_event_comment_user_insight_profile_api(event_id: str, comment_user_id: str) -> dict:
    try:
        payload = get_voc_event_comment_user_insight_profile(event_id, comment_user_id)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
    if not payload.get("comments") and not payload.get("profile_summary", {}).get("main_label"):
        raise HTTPException(status_code=404, detail="Comment user not found")
    return payload


@router.get("/api/voc/authors/{author_id}/detail")
def get_voc_author_detail_api(author_id: str) -> dict:
    try:
        payload = get_voc_author_detail(author_id)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
    if not payload.get("author"):
        raise HTTPException(status_code=404, detail="Author not found")
    return payload


@router.get("/api/voc/events/{event_id}")
def get_voc_event(event_id: str) -> dict:
    try:
        payload = get_voc_event_detail(event_id)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
    if not payload.get("overview"):
        raise HTTPException(status_code=404, detail="Event not found")
    return payload


@router.get("/api/display/system/emojis")
def display_emojis():
    return list_emoji_mappings(enabled_only=True)
