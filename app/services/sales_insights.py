from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

import psycopg
from psycopg.rows import dict_row

from app.services.asset_library import normalize_row
from app.services.profile_library import build_comment_user_id


def fetch_event_sales_lead_quality(conn: psycopg.Connection, event_id: str) -> dict[str, Any]:
    query = """
        SELECT
          coalesce(nullif(cm.comment_label_json ->> 'is_vehicle_related', ''), '未标注') AS is_vehicle_related,
          coalesce(nullif(cm.comment_label_json ->> 'comment_intent', ''), '未标注') AS comment_intent,
          coalesce(nullif(cm.comment_label_json ->> 'purchase_signal', ''), '未标注') AS purchase_signal,
          cm.comment_id,
          cm.content_id,
          cm.platform,
          cm.location,
          cm.comment_author_name,
          cm.comment_text,
          cm.published_at,
          cm.interaction_cnt
        FROM data_asset.dwd_comment cm
        JOIN data_asset.dwd_content c ON cm.content_id = c.content_id
        WHERE c.event_id = %s
          AND cm.comment_label_json IS NOT NULL
        ORDER BY cm.interaction_cnt DESC NULLS LAST, cm.published_at DESC NULLS LAST, cm.comment_id
        LIMIT 2000
    """
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(query, [event_id])
        rows = [normalize_row(dict(row)) for row in cur.fetchall()]
    for row in rows:
        row["comment_user_id"] = build_comment_user_id(row.get("platform"), row.get("comment_author_name"), row.get("location"))
    profile_map = fetch_latest_comment_user_profile_map(conn, sorted({row["comment_user_id"] for row in rows}))
    for row in rows:
        profile = profile_map.get(row["comment_user_id"], {})
        row["main_label"] = profile.get("main_label") or "未画像用户"
        row["main_dimension"] = profile.get("main_dimension")
    return build_sales_lead_quality_story(rows)


def build_sales_lead_quality_story(rows: list[dict[str, Any]]) -> dict[str, Any]:
    sales_intents = {"购买意向", "询价", "报价", "价格敏感", "到店", "试驾", "下订"}
    intent_order = {
        "询价": 1,
        "报价": 2,
        "价格敏感": 3,
        "到店": 4,
        "试驾": 5,
        "下订": 6,
        "对比": 7,
        "观望": 8,
        "购买意向": 9,
        "吐槽": 10,
        "闲聊": 11,
        "未标注": 99,
    }
    purchase_order = {"强": 1, "中": 2, "弱": 3, "无": 4, "未标注": 99}

    normalized = [
        {
            "is_vehicle_related": str(row.get("is_vehicle_related") or "未标注").strip() or "未标注",
            "comment_intent": str(row.get("comment_intent") or "未标注").strip() or "未标注",
            "purchase_signal": str(row.get("purchase_signal") or "未标注").strip() or "未标注",
            "comment_id": row.get("comment_id"),
            "comment_user_id": row.get("comment_user_id") or build_comment_user_id(row.get("platform"), row.get("comment_author_name"), row.get("location")),
            "main_label": row.get("main_label") or "未画像用户",
            "main_dimension": row.get("main_dimension"),
            "content_id": row.get("content_id"),
            "comment_author_name": row.get("comment_author_name"),
            "comment_text": row.get("comment_text") or "",
            "published_at": row.get("published_at"),
            "interaction_cnt": int(row.get("interaction_cnt") or 0),
        }
        for row in rows
    ]

    def distribution(key: str, order_map: dict[str, int] | None = None) -> list[dict[str, Any]]:
        counter = Counter(item[key] for item in normalized)
        total = sum(counter.values())
        return [
            {"label": label, "count": count, "rate": round(count * 100 / total, 1) if total else 0}
            for label, count in sorted(counter.items(), key=lambda item: (-item[1], order_map.get(item[0], 50) if order_map else item[0], item[0]))
        ]

    labeled_comment_count = len(normalized)
    vehicle_related_count = sum(1 for row in normalized if row["is_vehicle_related"] == "是")
    mid_high_rows = [row for row in normalized if row["purchase_signal"] in {"中", "强"}]
    strong_rows = [row for row in normalized if row["purchase_signal"] == "强"]
    sales_intent_rows = [
        row
        for row in normalized
        if row["is_vehicle_related"] == "是"
        and (row["comment_intent"] in sales_intents or row["purchase_signal"] in {"中", "强"})
    ]
    non_sales_intent_count = max(vehicle_related_count - len(sales_intent_rows), 0)
    intent_distribution = distribution("comment_intent", intent_order)
    purchase_signal_distribution = distribution("purchase_signal", purchase_order)
    evidence_comments = sorted(mid_high_rows, key=lambda row: (-row["interaction_cnt"], row.get("published_at") or "", row.get("comment_id") or ""))[:6]
    top_intent = intent_distribution[0]["label"] if intent_distribution else None

    if labeled_comment_count:
        conclusion = (
            f"本事件已打标评论 {labeled_comment_count} 条，"
            f"车相关评论率 {round(vehicle_related_count * 100 / labeled_comment_count, 1)}%，"
            f"中/强购买信号占 {round(len(mid_high_rows) * 100 / labeled_comment_count, 1)}%，"
            f"主要用户意图为「{top_intent}」。"
        )
    else:
        conclusion = "暂未解析到销售意向标签。补入 comment_label_json.purchase_signal 和 comment_intent 后，这里会展示线索意向质量。"

    return {
        "summary": {
            "labeled_comment_count": labeled_comment_count,
            "vehicle_related_count": vehicle_related_count,
            "vehicle_related_rate": round(vehicle_related_count * 100 / labeled_comment_count, 1) if labeled_comment_count else 0,
            "sales_intent_comment_count": len(sales_intent_rows),
            "sales_intent_rate": round(len(sales_intent_rows) * 100 / labeled_comment_count, 1) if labeled_comment_count else 0,
            "mid_high_purchase_signal_count": len(mid_high_rows),
            "mid_high_purchase_signal_rate": round(len(mid_high_rows) * 100 / labeled_comment_count, 1) if labeled_comment_count else 0,
            "strong_purchase_signal_count": len(strong_rows),
            "strong_purchase_signal_rate": round(len(strong_rows) * 100 / labeled_comment_count, 1) if labeled_comment_count else 0,
            "top_intent": top_intent,
            "rule_based_conclusion": conclusion,
        },
        "intent_distribution": intent_distribution,
        "purchase_signal_distribution": purchase_signal_distribution,
        "sankey": build_sales_lead_sankey(
            labeled_comment_count=labeled_comment_count,
            vehicle_related_count=vehicle_related_count,
            sales_intent_rows=sales_intent_rows,
            non_sales_intent_count=non_sales_intent_count,
        ),
        "profile_segments": build_sales_lead_profile_segments(
            normalized=normalized,
            sales_intent_rows=sales_intent_rows,
        ),
        "evidence_comments": evidence_comments,
    }


def build_sales_lead_profile_segments(
    normalized: list[dict[str, Any]],
    sales_intent_rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    sales_intent_ids = {id(row) for row in sales_intent_rows}

    def is_sales_intent(row: dict[str, Any]) -> bool:
        return id(row) in sales_intent_ids

    segment_definitions: list[tuple[str, str, list[dict[str, Any]]]] = [
        ("all", "全部已打标评论", normalized),
        ("vehicle_related", "车相关", [row for row in normalized if row["is_vehicle_related"] == "是"]),
        ("not_vehicle_related", "非车相关", [row for row in normalized if row["is_vehicle_related"] != "是"]),
        ("sales_intent", "销售相关意图", sales_intent_rows),
        (
            "non_sales_intent",
            "非销售相关意图",
            [row for row in normalized if row["is_vehicle_related"] == "是" and not is_sales_intent(row)],
        ),
        ("signal_strong", "强购买信号", [row for row in sales_intent_rows if row["purchase_signal"] == "强"]),
        ("signal_mid", "中购买信号", [row for row in sales_intent_rows if row["purchase_signal"] == "中"]),
        ("signal_weak", "弱购买信号", [row for row in sales_intent_rows if row["purchase_signal"] == "弱"]),
        ("signal_none", "无购买信号", [row for row in sales_intent_rows if row["purchase_signal"] == "无"]),
        (
            "signal_unknown",
            "未标注购买信号",
            [row for row in sales_intent_rows if row["purchase_signal"] not in {"强", "中", "弱", "无"}],
        ),
    ]
    link_segments = [
        ("all->vehicle_related", "全部已打标评论 -> 车相关", [row for row in normalized if row["is_vehicle_related"] == "是"]),
        ("all->not_vehicle_related", "全部已打标评论 -> 非车相关", [row for row in normalized if row["is_vehicle_related"] != "是"]),
        ("vehicle_related->sales_intent", "车相关 -> 销售相关意图", sales_intent_rows),
        (
            "vehicle_related->non_sales_intent",
            "车相关 -> 非销售相关意图",
            [row for row in normalized if row["is_vehicle_related"] == "是" and not is_sales_intent(row)],
        ),
        ("sales_intent->signal_strong", "销售相关意图 -> 强购买信号", [row for row in sales_intent_rows if row["purchase_signal"] == "强"]),
        ("sales_intent->signal_mid", "销售相关意图 -> 中购买信号", [row for row in sales_intent_rows if row["purchase_signal"] == "中"]),
        ("sales_intent->signal_weak", "销售相关意图 -> 弱购买信号", [row for row in sales_intent_rows if row["purchase_signal"] == "弱"]),
        ("sales_intent->signal_none", "销售相关意图 -> 无购买信号", [row for row in sales_intent_rows if row["purchase_signal"] == "无"]),
    ]
    return [build_sales_profile_segment(segment_id, label, rows) for segment_id, label, rows in segment_definitions + link_segments]


def dominant_purchase_signal(rows: list[dict[str, Any]]) -> str:
    signal_priority = ["强", "中", "弱", "无"]
    signals = [str(row.get("purchase_signal") or "").strip() for row in rows]
    for signal in signal_priority:
        if signal in signals:
            return signal
    return signals[0] if signals and signals[0] else "未标注"


def build_sales_profile_segment(segment_id: str, label: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    user_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        user_groups[str(row.get("comment_user_id") or "unknown_user")].append(row)
    label_counter = Counter()
    users = []
    for comment_user_id, user_rows in user_groups.items():
        ordered_rows = sorted(user_rows, key=lambda row: (-int(row.get("interaction_cnt") or 0), row.get("published_at") or ""))
        first = ordered_rows[0]
        main_label = first.get("main_label") or "未画像用户"
        purchase_signal = dominant_purchase_signal(user_rows)
        label_counter[main_label] += 1
        users.append(
            {
                "comment_user_id": comment_user_id,
                "comment_author_name": first.get("comment_author_name") or "未命名用户",
                "main_label": main_label,
                "main_dimension": first.get("main_dimension"),
                "purchase_signal": purchase_signal,
                "comment_count": len(user_rows),
                "mid_high_purchase_signal_count": sum(1 for row in user_rows if row.get("purchase_signal") in {"中", "强"}),
                "representative_comment": first.get("comment_text") or "",
            }
        )
    user_count = len(user_groups)
    profile_distribution = [
        {"main_label": label_name, "user_count": count, "rate": round(count * 100 / user_count, 1) if user_count else 0}
        for label_name, count in sorted(label_counter.items(), key=lambda item: (-item[1], item[0]))
    ]
    users.sort(key=lambda item: (-item["mid_high_purchase_signal_count"], -item["comment_count"], item["comment_author_name"]))
    return {
        "segment_id": segment_id,
        "label": label,
        "summary": {
            "user_count": user_count,
            "comment_count": len(rows),
            "mid_high_purchase_signal_count": sum(1 for row in rows if row.get("purchase_signal") in {"中", "强"}),
            "content_count": len({row.get("content_id") for row in rows if row.get("content_id")}),
        },
        "profile_distribution": profile_distribution,
        "users": users[:50],
    }


def build_sales_lead_sankey(
    labeled_comment_count: int,
    vehicle_related_count: int,
    sales_intent_rows: list[dict[str, Any]],
    non_sales_intent_count: int,
) -> dict[str, Any]:
    signal_counter = Counter(row["purchase_signal"] for row in sales_intent_rows)
    nodes = [
        {"id": "all", "label": "全部已打标评论", "layer": 0},
        {"id": "vehicle_related", "label": "车相关", "layer": 1},
        {"id": "not_vehicle_related", "label": "非车相关", "layer": 1},
        {"id": "sales_intent", "label": "销售相关意图", "layer": 2},
        {"id": "non_sales_intent", "label": "非销售相关意图", "layer": 2},
        {"id": "signal_strong", "label": "强购买信号", "layer": 3},
        {"id": "signal_mid", "label": "中购买信号", "layer": 3},
        {"id": "signal_weak", "label": "弱购买信号", "layer": 3},
        {"id": "signal_none", "label": "无购买信号", "layer": 3},
        {"id": "signal_unknown", "label": "未标注购买信号", "layer": 3},
    ]
    signal_map = {
        "强": "signal_strong",
        "中": "signal_mid",
        "弱": "signal_weak",
        "无": "signal_none",
    }
    links = [
        {"source": "all", "target": "vehicle_related", "value": vehicle_related_count},
        {"source": "all", "target": "not_vehicle_related", "value": max(labeled_comment_count - vehicle_related_count, 0)},
        {"source": "vehicle_related", "target": "sales_intent", "value": len(sales_intent_rows)},
        {"source": "vehicle_related", "target": "non_sales_intent", "value": non_sales_intent_count},
    ]
    for signal, count in signal_counter.items():
        links.append({"source": "sales_intent", "target": signal_map.get(signal, "signal_unknown"), "value": count})
    return {
        "nodes": nodes,
        "links": [link for link in links if int(link["value"] or 0) > 0],
    }


def fetch_event_sales_lead_source_efficiency(conn: psycopg.Connection, event_id: str) -> dict[str, Any]:
    query = """
        SELECT
          coalesce(nullif(c.platform, ''), coalesce(nullif(cm.platform, ''), '未标注平台')) AS platform,
          c.content_id,
          coalesce(nullif(c.title, ''), '未命名内容') AS title,
          c.source_url,
          coalesce(nullif(a.author_name, ''), '未标注作者') AS author_name,
          coalesce(nullif(cm.comment_label_json ->> 'comment_intent', ''), '未标注') AS comment_intent,
          coalesce(nullif(cm.comment_label_json ->> 'purchase_signal', ''), '未标注') AS purchase_signal,
          cm.comment_id,
          cm.comment_author_name,
          cm.comment_text,
          cm.published_at,
          cm.interaction_cnt
        FROM data_asset.dwd_comment cm
        JOIN data_asset.dwd_content c ON cm.content_id = c.content_id
        LEFT JOIN data_asset.dwd_author a ON c.author_id = a.author_id
        WHERE c.event_id = %s
          AND cm.comment_label_json IS NOT NULL
        ORDER BY cm.interaction_cnt DESC NULLS LAST, cm.published_at DESC NULLS LAST, cm.comment_id
        LIMIT 3000
    """
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(query, [event_id])
        rows = [normalize_row(dict(row)) for row in cur.fetchall()]
    return build_sales_lead_source_efficiency(rows)


def build_sales_lead_source_efficiency(rows: list[dict[str, Any]]) -> dict[str, Any]:
    high_signals = {"中", "强"}
    inquiry_intents = {"询价", "报价", "价格敏感", "到店", "试驾"}
    normalized = [
        {
            "platform": str(row.get("platform") or "未标注平台").strip() or "未标注平台",
            "content_id": row.get("content_id") or "",
            "title": row.get("title") or "未命名内容",
            "source_url": row.get("source_url"),
            "author_name": row.get("author_name") or "未标注作者",
            "comment_intent": str(row.get("comment_intent") or "未标注").strip() or "未标注",
            "purchase_signal": str(row.get("purchase_signal") or "未标注").strip() or "未标注",
            "comment_id": row.get("comment_id"),
            "comment_author_name": row.get("comment_author_name"),
            "comment_text": row.get("comment_text") or "",
            "published_at": row.get("published_at"),
            "interaction_cnt": int(row.get("interaction_cnt") or 0),
        }
        for row in rows
    ]
    high_rows = [row for row in normalized if row["purchase_signal"] in high_signals]
    strong_rows = [row for row in normalized if row["purchase_signal"] == "强"]
    inquiry_rows = [row for row in normalized if row["comment_intent"] in inquiry_intents]

    platform_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    content_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in normalized:
        platform_groups[row["platform"]].append(row)
        if row["content_id"]:
            content_groups[str(row["content_id"])].append(row)

    platform_efficiency = []
    for platform, group_rows in platform_groups.items():
        platform_high_rows = [row for row in group_rows if row["purchase_signal"] in high_signals]
        platform_strong_rows = [row for row in group_rows if row["purchase_signal"] == "强"]
        platform_mid_rows = [row for row in group_rows if row["purchase_signal"] == "中"]
        platform_low_rows = [row for row in group_rows if row["purchase_signal"] == "弱"]
        platform_efficiency.append(
            {
                "platform": platform,
                "comment_count": len(group_rows),
                "high_intent_comment_count": len(platform_high_rows),
                "strong_signal_comment_count": len(platform_strong_rows),
                "mid_signal_comment_count": len(platform_mid_rows),
                "low_signal_comment_count": len(platform_low_rows),
                "high_intent_rate": round(len(platform_high_rows) * 100 / len(group_rows), 1) if group_rows else 0,
            }
        )
    platform_efficiency.sort(key=lambda item: (-item["high_intent_comment_count"], -item["high_intent_rate"], item["platform"]))

    content_leads = []
    for content_id, group_rows in content_groups.items():
        content_high_rows = [row for row in group_rows if row["purchase_signal"] in high_signals]
        if not content_high_rows:
            continue
        first = group_rows[0]
        intent_counter = Counter(row["comment_intent"] for row in content_high_rows)
        dominant_intent = sorted(intent_counter.items(), key=lambda item: (-item[1], item[0]))[0][0]
        content_leads.append(
            {
                "content_id": content_id,
                "title": first["title"],
                "platform": first["platform"],
                "author_name": first["author_name"],
                "source_url": first["source_url"],
                "comment_count": len(group_rows),
                "high_intent_comment_count": len(content_high_rows),
                "strong_signal_comment_count": sum(1 for row in content_high_rows if row["purchase_signal"] == "强"),
                "dominant_intent": dominant_intent,
            }
        )
    content_leads.sort(key=lambda item: (-item["high_intent_comment_count"], -item["strong_signal_comment_count"], item["title"]))

    follow_up_rows = [row for row in normalized if row["purchase_signal"] in {"强", "中", "弱"}]
    lead_comments = sorted(follow_up_rows, key=lambda row: (-row["interaction_cnt"], row.get("published_at") or "", row.get("comment_id") or ""))[:20]
    source_platform_count = len({row["platform"] for row in high_rows})
    top_platform = platform_efficiency[0]["platform"] if platform_efficiency else None
    top_content = content_leads[0]["title"] if content_leads else None
    if normalized:
        conclusion = (
            f"本事件识别到中/强购买信号 {len(high_rows)} 条，其中强购买信号 {len(strong_rows)} 条；"
            f"主要线索来源平台为「{top_platform or '暂无'}」，高意向内容集中在「{top_content or '暂无'}」。"
        )
    else:
        conclusion = "暂未识别到销售线索来源数据。补入 comment_label_json.purchase_signal 和 comment_intent 后，这里会展示平台与内容的线索效率。"

    return {
        "summary": {
            "comment_count": len(normalized),
            "high_intent_comment_count": len(high_rows),
            "strong_signal_comment_count": len(strong_rows),
            "inquiry_comment_count": len(inquiry_rows),
            "source_platform_count": source_platform_count,
            "top_platform": top_platform,
            "top_content": top_content,
            "rule_based_conclusion": conclusion,
        },
        "platform_efficiency": platform_efficiency[:10],
        "content_leads": content_leads[:10],
        "lead_comments": lead_comments,
    }


def fetch_latest_comment_user_profile_map(conn: psycopg.Connection, comment_user_ids: list[str]) -> dict[str, dict[str, Any]]:
    if not comment_user_ids:
        return {}
    query = """
        SELECT DISTINCT ON (comment_user_id)
               comment_user_id,
               coalesce(nullif(main_label, ''), '未画像用户') AS main_label,
               main_dimension,
               main_score,
               profile_batch,
               updated_time
        FROM data_asset.user_profile_comment_result
        WHERE comment_user_id = ANY(%s)
        ORDER BY comment_user_id, updated_time DESC NULLS LAST, comment_user_profile_id DESC
    """
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(query, [comment_user_ids])
        return {row["comment_user_id"]: normalize_row(dict(row)) for row in cur.fetchall()}
