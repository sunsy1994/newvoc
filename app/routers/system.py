from __future__ import annotations

import psycopg
from pydantic import BaseModel
from fastapi import APIRouter, HTTPException

from app.services.data_lineage import (
    create_lineage_edge,
    create_lineage_node,
    delete_lineage_edge,
    get_lineage_detail,
    list_lineage_nodes,
    update_lineage_node,
)
from app.services.emoji_dictionary import list_emoji_mappings, save_emoji_mapping
from app.services.system_settings import (
    get_default_ai_config,
    list_prompt_templates,
    save_default_ai_config,
    save_prompt_template,
)

router = APIRouter()


class AiConfigSaveRequest(BaseModel):
    base_url: str
    api_key: str | None = None
    model_name: str
    timeout_seconds: int = 60
    is_enabled: bool = True


class PromptTemplateSaveRequest(BaseModel):
    prompt_name: str
    prompt_scene: str
    prompt_version: str
    prompt_content: str
    is_default: bool = False
    is_enabled: bool = True


class EmojiMappingSaveRequest(BaseModel):
    emoji_code: str
    emoji_type: str = "emoji"
    emoji_value: str
    display_name: str | None = None
    is_enabled: bool = True


class LineageNodeCreateRequest(BaseModel):
    lineage_code: str = ""
    lineage_name: str = ""
    node_kind: str = ""
    generation_type: str = ""
    business_domain: str = ""
    business_definition: str = ""
    calculation_logic: str = ""
    implementation_ref: str = ""
    prompt_scene: str = ""
    owner: str = ""
    status: str = "draft"


class LineageNodeUpdateRequest(BaseModel):
    lineage_name: str | None = None
    node_kind: str | None = None
    generation_type: str | None = None
    business_domain: str | None = None
    business_definition: str | None = None
    calculation_logic: str | None = None
    implementation_ref: str | None = None
    prompt_scene: str | None = None
    owner: str | None = None
    status: str | None = None


class LineageEdgeCreateRequest(BaseModel):
    upstream_code: str = ""
    downstream_code: str = ""
    relation_type: str = ""
    relation_description: str = ""


@router.get("/api/system/data-lineage")
def get_system_data_lineage(
    q: str | None = None,
    node_kind: str | None = None,
    business_domain: str | None = None,
    generation_type: str | None = None,
    status: str | None = None,
) -> dict:
    try:
        return list_lineage_nodes(
            q=q,
            node_kind=node_kind,
            business_domain=business_domain,
            generation_type=generation_type,
            status=status,
        )
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/system/data-lineage/{lineage_code}")
def get_system_data_lineage_detail(lineage_code: str) -> dict:
    try:
        result = get_lineage_detail(lineage_code)
        if result is None:
            raise HTTPException(status_code=404, detail="血缘节点不存在")
        return result
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.post("/api/system/data-lineage/nodes")
def create_system_data_lineage_node(payload: LineageNodeCreateRequest) -> dict:
    try:
        return create_lineage_node(payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=400, detail="血缘编码已存在")
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.put("/api/system/data-lineage/nodes/{lineage_code}")
def update_system_data_lineage_node(lineage_code: str, payload: LineageNodeUpdateRequest) -> dict:
    try:
        result = update_lineage_node(lineage_code, payload.model_dump(exclude_unset=True))
        if result is None:
            raise HTTPException(status_code=404, detail="血缘节点不存在")
        return result
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.post("/api/system/data-lineage/edges")
def create_system_data_lineage_edge(payload: LineageEdgeCreateRequest) -> dict:
    try:
        return create_lineage_edge(payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=400, detail="血缘关系已存在")
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.delete("/api/system/data-lineage/edges/{edge_id}")
def delete_system_data_lineage_edge(edge_id: int) -> dict:
    try:
        if not delete_lineage_edge(edge_id):
            raise HTTPException(status_code=404, detail="关系不存在或属于受保护的系统关系")
        return {"deleted": True, "edge_id": edge_id}
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/system/ai-config")
def get_system_ai_config() -> dict:
    try:
        return get_default_ai_config()
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.put("/api/system/ai-config")
def save_system_ai_config(payload: AiConfigSaveRequest) -> dict:
    try:
        return save_default_ai_config(payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/system/prompts")
def get_system_prompts(scene: str | None = None) -> dict:
    try:
        return list_prompt_templates(scene=scene)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.post("/api/system/prompts")
def save_system_prompt(payload: PromptTemplateSaveRequest) -> dict:
    try:
        return save_prompt_template(payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.get("/api/system/emojis")
def get_system_emojis(enabled_only: bool = False) -> dict:
    try:
        return list_emoji_mappings(enabled_only=enabled_only)
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")


@router.post("/api/system/emojis")
def save_system_emoji(payload: EmojiMappingSaveRequest) -> dict:
    try:
        return save_emoji_mapping(payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail=f"PostgreSQL connection/query failed: {exc}")
