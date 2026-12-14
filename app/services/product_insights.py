from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

import psycopg
from psycopg.rows import dict_row

from app.services.asset_library import normalize_row


def fetch_event_product_focus_story(conn: psycopg.Connection, event_id: str) -> dict[str, Any]:
    query = """
        WITH aspect_rows AS (
          SELECT aspect AS aspect,
                 cm.comment_label_json ->> 'comment_sentiment' AS sentiment,
                 cm.comment_label_json ->> 'purchase_signal' AS purchase_signal
          FROM data_asset.dwd_comment cm
          JOIN data_asset.dwd_content c ON cm.content_id = c.content_id
          CROSS JOIN LATERAL jsonb_array_elements_text(
            CASE
              WHEN jsonb_typeof(cm.comment_label_json -> 'mentioned_aspect') = 'array'
                THEN cm.comment_label_json -> 'mentioned_aspect'
              WHEN cm.comment_label_json ? 'mentioned_aspect'
                THEN jsonb_build_array(cm.comment_label_json ->> 'mentioned_aspect')
              ELSE '[]'::jsonb
            END
          ) AS aspect
          WHERE c.event_id = %s
            AND cm.comment_label_json IS NOT NULL
            AND coalesce(aspect, '') <> ''
        )
        SELECT aspect,
               count(*)::bigint AS comment_count,
               count(*) FILTER (WHERE sentiment = '正向')::bigint AS positive_count,
               count(*) FILTER (WHERE sentiment = '负向')::bigint AS negative_count,
               count(*) FILTER (WHERE purchase_signal IN ('中', '强'))::bigint AS purchase_signal_count
        FROM aspect_rows
        GROUP BY aspect
        ORDER BY comment_count DESC, positive_count DESC, negative_count DESC, aspect
        LIMIT 20
    """
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(query, [event_id])
        rows = [normalize_row(dict(row)) for row in cur.fetchall()]
    return build_product_focus_story(rows)


def build_product_focus_story(rows: list[dict[str, Any]]) -> dict[str, Any]:
    aspects = []
    total_mentions = sum(int(row.get("comment_count") or 0) for row in rows)
    for row in rows:
        comment_count = int(row.get("comment_count") or 0)
        positive_count = int(row.get("positive_count") or 0)
        negative_count = int(row.get("negative_count") or 0)
        purchase_signal_count = int(row.get("purchase_signal_count") or 0)
        aspects.append(
            {
                "aspect": row.get("aspect") or "未标注产品点",
                "comment_count": comment_count,
                "mention_rate": round(comment_count * 100 / total_mentions, 1) if total_mentions else 0,
                "positive_count": positive_count,
                "positive_rate": round(positive_count * 100 / comment_count, 1) if comment_count else 0,
                "negative_count": negative_count,
                "negative_rate": round(negative_count * 100 / comment_count, 1) if comment_count else 0,
                "purchase_signal_count": purchase_signal_count,
                "purchase_signal_rate": round(purchase_signal_count * 100 / comment_count, 1) if comment_count else 0,
            }
        )
    top_aspect = aspects[0] if aspects else None
    positive_aspect = max(aspects, key=lambda item: (item["positive_count"], item["comment_count"]), default=None)
    negative_aspect = max(aspects, key=lambda item: (item["negative_count"], item["comment_count"]), default=None)
    if top_aspect:
        conclusion = (
            f"用户讨论车本身时，最集中的产品点是「{top_aspect['aspect']}」，"
            f"贡献 {top_aspect['mention_rate']}% 产品点提及；"
            f"其中正向最高的是「{positive_aspect['aspect']}」，负向压力最高的是「{negative_aspect['aspect']}」。"
        )
    else:
        conclusion = "暂未从 comment_label_json 中解析到产品关注点。补入 mentioned_aspect 后，这里会展示用户讨论了哪些产品点。"
    return {
        "summary": {
            "top_aspect": top_aspect["aspect"] if top_aspect else None,
            "aspect_count": len(aspects),
            "total_mentions": total_mentions,
            "top_positive_aspect": positive_aspect["aspect"] if positive_aspect else None,
            "top_negative_aspect": negative_aspect["aspect"] if negative_aspect else None,
            "rule_based_conclusion": conclusion,
        },
        "aspects": aspects,
    }


def build_product_opportunity_story(aspects: list[dict[str, Any]]) -> dict[str, Any]:
    def build_items(score_key: str, rate_key: str, category: str) -> list[dict[str, Any]]:
        items = []
        for aspect in aspects:
            mention_rate = float(aspect.get("mention_rate") or 0)
            rate = float(aspect.get(rate_key) or 0)
            score = round(mention_rate * rate / 100, 1)
            if score <= 0:
                continue
            items.append(
                {
                    "aspect": aspect.get("aspect") or "未标注产品点",
                    "category": category,
                    "comment_count": int(aspect.get("comment_count") or 0),
                    "mention_rate": mention_rate,
                    "positive_rate": float(aspect.get("positive_rate") or 0),
                    "negative_rate": float(aspect.get("negative_rate") or 0),
                    "purchase_signal_rate": float(aspect.get("purchase_signal_rate") or 0),
                    "opportunity_score": score,
                    "score_key": score_key,
                    "reason": f"提及率 {mention_rate:.1f}% × {category}率 {rate:.1f}%",
                }
            )
        return sorted(items, key=lambda item: (item["opportunity_score"], item["comment_count"]), reverse=True)[:5]

    surprise_points = build_items("surprise_score", "positive_rate", "惊喜")
    pain_points = build_items("pain_score", "negative_rate", "风险")
    conversion_points = build_items("conversion_score", "purchase_signal_rate", "转化")

    surprise_point = surprise_points[0]["aspect"] if surprise_points else None
    pain_point = pain_points[0]["aspect"] if pain_points else None
    conversion_point = conversion_points[0]["aspect"] if conversion_points else None

    if surprise_point or pain_point or conversion_point:
        conclusion = (
            f"产品机会优先级显示：惊喜点集中在「{surprise_point or '暂无'}」，"
            f"吐槽压力集中在「{pain_point or '暂无'}」，"
            f"转化信号集中在「{conversion_point or '暂无'}」。"
        )
    else:
        conclusion = "暂未形成稳定的产品机会优先级。补充评论标签后，可识别惊喜点、吐槽点和转化点。"

    return {
        "summary": {
            "surprise_point": surprise_point,
            "pain_point": pain_point,
            "conversion_point": conversion_point,
            "rule_based_conclusion": conclusion,
        },
        "surprise_points": surprise_points,
        "pain_points": pain_points,
        "conversion_points": conversion_points,
    }


def fetch_event_product_focus_story(conn: psycopg.Connection, event_id: str) -> dict[str, Any]:
    query = """
        WITH aspect_rows AS (
          SELECT aspect AS aspect,
                 cm.comment_label_json ->> 'comment_sentiment' AS sentiment,
                 cm.comment_label_json ->> 'purchase_signal' AS purchase_signal,
                 cm.comment_id,
                 cm.comment_author_name,
                 cm.comment_text,
                 cm.published_at,
                 cm.interaction_cnt
          FROM data_asset.dwd_comment cm
          JOIN data_asset.dwd_content c ON cm.content_id = c.content_id
          CROSS JOIN LATERAL jsonb_array_elements_text(
            CASE
              WHEN jsonb_typeof(cm.comment_label_json -> 'mentioned_aspect') = 'array'
                THEN cm.comment_label_json -> 'mentioned_aspect'
              WHEN cm.comment_label_json ? 'mentioned_aspect'
                THEN jsonb_build_array(cm.comment_label_json ->> 'mentioned_aspect')
              ELSE '[]'::jsonb
            END
          ) AS aspect
          WHERE c.event_id = %s
            AND cm.comment_label_json IS NOT NULL
            AND coalesce(aspect, '') <> ''
        ),
        aspect_stats AS (
          SELECT aspect,
                 count(*)::bigint AS comment_count,
                 count(*) FILTER (WHERE sentiment = '正向')::bigint AS positive_count,
                 count(*) FILTER (WHERE sentiment = '负向')::bigint AS negative_count,
                 count(*) FILTER (WHERE purchase_signal IN ('中', '强'))::bigint AS purchase_signal_count
          FROM aspect_rows
          GROUP BY aspect
        ),
        ranked_comments AS (
          SELECT aspect, comment_id, comment_author_name, comment_text, published_at, interaction_cnt,
                 row_number() OVER (
                   PARTITION BY aspect
                   ORDER BY interaction_cnt DESC NULLS LAST, published_at DESC NULLS LAST, comment_id
                 ) AS rn
          FROM aspect_rows
        ),
        comment_evidence AS (
          SELECT aspect,
                 jsonb_agg(
                   jsonb_build_object(
                     'comment_id', comment_id,
                     'comment_author_name', comment_author_name,
                     'comment_text', comment_text,
                     'published_at', published_at,
                     'interaction_cnt', interaction_cnt
                   )
                   ORDER BY interaction_cnt DESC NULLS LAST, published_at DESC NULLS LAST, comment_id
                 ) AS evidence_comments
          FROM ranked_comments
          WHERE rn <= 8
          GROUP BY aspect
        )
        SELECT s.aspect,
               s.comment_count,
               s.positive_count,
               s.negative_count,
               s.purchase_signal_count,
               coalesce(e.evidence_comments, '[]'::jsonb) AS evidence_comments
        FROM aspect_stats s
        LEFT JOIN comment_evidence e ON s.aspect = e.aspect
        ORDER BY s.comment_count DESC, s.positive_count DESC, s.negative_count DESC, s.aspect
        LIMIT 20
    """
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(query, [event_id])
        rows = [normalize_row(dict(row)) for row in cur.fetchall()]
    return build_product_focus_story(rows)


def build_product_focus_story(rows: list[dict[str, Any]]) -> dict[str, Any]:
    aspects = []
    total_mentions = sum(int(row.get("comment_count") or 0) for row in rows)
    for row in rows:
        comment_count = int(row.get("comment_count") or 0)
        positive_count = int(row.get("positive_count") or 0)
        negative_count = int(row.get("negative_count") or 0)
        purchase_signal_count = int(row.get("purchase_signal_count") or 0)
        aspects.append(
            {
                "aspect": row.get("aspect") or "未标注产品点",
                "comment_count": comment_count,
                "mention_rate": round(comment_count * 100 / total_mentions, 1) if total_mentions else 0,
                "positive_count": positive_count,
                "positive_rate": round(positive_count * 100 / comment_count, 1) if comment_count else 0,
                "negative_count": negative_count,
                "negative_rate": round(negative_count * 100 / comment_count, 1) if comment_count else 0,
                "purchase_signal_count": purchase_signal_count,
                "purchase_signal_rate": round(purchase_signal_count * 100 / comment_count, 1) if comment_count else 0,
                "evidence_comments": row.get("evidence_comments") or [],
            }
        )
    top_aspect = aspects[0] if aspects else None
    positive_aspect = max(aspects, key=lambda item: (item["positive_count"], item["comment_count"]), default=None)
    negative_aspect = max(aspects, key=lambda item: (item["negative_count"], item["comment_count"]), default=None)
    if top_aspect:
        conclusion = (
            f"用户讨论车本身时，最集中的产品点是「{top_aspect['aspect']}」，"
            f"贡献 {top_aspect['mention_rate']}% 产品点提及；"
            f"其中正向最高的是「{positive_aspect['aspect']}」，负向压力最高的是「{negative_aspect['aspect']}」。"
        )
    else:
        conclusion = "暂未从 comment_label_json 中解析到产品关注点。补入 mentioned_aspect 后，这里会展示用户讨论了哪些产品点。"
    return {
        "summary": {
            "top_aspect": top_aspect["aspect"] if top_aspect else None,
            "aspect_count": len(aspects),
            "total_mentions": total_mentions,
            "top_positive_aspect": positive_aspect["aspect"] if positive_aspect else None,
            "top_negative_aspect": negative_aspect["aspect"] if negative_aspect else None,
            "rule_based_conclusion": conclusion,
        },
        "aspects": aspects,
    }


def build_product_opportunity_story(aspects: list[dict[str, Any]]) -> dict[str, Any]:
    def build_items(score_key: str, rate_key: str, category: str) -> list[dict[str, Any]]:
        items = []
        for aspect in aspects:
            mention_rate = float(aspect.get("mention_rate") or 0)
            rate = float(aspect.get(rate_key) or 0)
            score = round(mention_rate * rate / 100, 1)
            if score <= 0:
                continue
            items.append(
                {
                    "aspect": aspect.get("aspect") or "未标注产品点",
                    "category": category,
                    "comment_count": int(aspect.get("comment_count") or 0),
                    "mention_rate": mention_rate,
                    "positive_rate": float(aspect.get("positive_rate") or 0),
                    "negative_rate": float(aspect.get("negative_rate") or 0),
                    "purchase_signal_rate": float(aspect.get("purchase_signal_rate") or 0),
                    "opportunity_score": score,
                    "score_key": score_key,
                    "reason": f"提及率 {mention_rate:.1f}% × {category}率 {rate:.1f}%",
                    "evidence_comments": aspect.get("evidence_comments") or [],
                }
            )
        return sorted(items, key=lambda item: (item["opportunity_score"], item["comment_count"]), reverse=True)[:5]

    surprise_points = build_items("surprise_score", "positive_rate", "惊喜")
    pain_points = build_items("pain_score", "negative_rate", "风险")
    conversion_points = build_items("conversion_score", "purchase_signal_rate", "转化")

    surprise_point = surprise_points[0]["aspect"] if surprise_points else None
    pain_point = pain_points[0]["aspect"] if pain_points else None
    conversion_point = conversion_points[0]["aspect"] if conversion_points else None

    if surprise_point or pain_point or conversion_point:
        conclusion = (
            f"产品机会优先级显示：惊喜点集中在「{surprise_point or '暂无'}」，"
            f"吐槽压力集中在「{pain_point or '暂无'}」，"
            f"转化信号集中在「{conversion_point or '暂无'}」。"
        )
    else:
        conclusion = "暂未形成稳定的产品机会优先级。补充评论标签后，可识别惊喜点、吐槽点和转化点。"

    return {
        "summary": {
            "surprise_point": surprise_point,
            "pain_point": pain_point,
            "conversion_point": conversion_point,
            "rule_based_conclusion": conclusion,
        },
        "surprise_points": surprise_points,
        "pain_points": pain_points,
        "conversion_points": conversion_points,
    }


def fetch_event_product_pko_story(conn: psycopg.Connection, event_id: str) -> dict[str, Any]:
    query = """
        WITH extracted AS (
          SELECT
            coalesce(
              nullif(cm.comment_label_json #>> '{pko,target}', ''),
              nullif(cm.comment_label_json ->> 'pko_target', '')
            ) AS target,
            coalesce(
              nullif(cm.comment_label_json #>> '{pko,dimension}', ''),
              nullif(cm.comment_label_json ->> 'pko_dimension', '')
            ) AS dimension,
            coalesce(
              nullif(cm.comment_label_json #>> '{pko,result}', ''),
              nullif(cm.comment_label_json ->> 'pko_result', '')
            ) AS result,
            coalesce(
              nullif(cm.comment_label_json #>> '{pko,reason}', ''),
              nullif(cm.comment_label_json ->> 'pko_reason', '')
            ) AS reason,
            coalesce(
              nullif(cm.comment_label_json #>> '{pko,has_pko}', ''),
              nullif(cm.comment_label_json ->> 'has_pko', '')
            ) AS has_pko,
            cm.comment_id,
            cm.comment_author_name,
            cm.comment_text,
            cm.published_at,
            cm.interaction_cnt
          FROM data_asset.dwd_comment cm
          JOIN data_asset.dwd_content c ON cm.content_id = c.content_id
          WHERE c.event_id = %s
            AND cm.comment_label_json IS NOT NULL
        )
        SELECT target, dimension, result, reason, comment_id, comment_author_name, comment_text, published_at, interaction_cnt
        FROM extracted
        WHERE (
            coalesce(has_pko, '') IN ('是', '有', 'true', 'TRUE', '1', 'yes', 'YES')
            OR coalesce(target, '') <> ''
            OR coalesce(dimension, '') <> ''
            OR coalesce(result, '') <> ''
          )
        ORDER BY interaction_cnt DESC NULLS LAST, published_at DESC NULLS LAST, comment_id
        LIMIT 500
    """
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(query, [event_id])
        rows = [normalize_row(dict(row)) for row in cur.fetchall()]
    return build_product_pko_story(rows)


def build_product_pko_story(rows: list[dict[str, Any]]) -> dict[str, Any]:
    def clean_label(value: Any, fallback: str) -> str:
        text = str(value or "").strip()
        return text if text else fallback

    normalized = []
    for row in rows:
        normalized.append(
            {
                "target": clean_label(row.get("target"), "未标注对比对象"),
                "dimension": clean_label(row.get("dimension"), "未标注维度"),
                "result": clean_label(row.get("result"), "无明确判断"),
                "reason": str(row.get("reason") or "").strip(),
                "comment_id": row.get("comment_id"),
                "comment_author_name": row.get("comment_author_name"),
                "comment_text": row.get("comment_text") or "",
                "published_at": row.get("published_at"),
                "interaction_cnt": int(row.get("interaction_cnt") or 0),
            }
        )

    def distribution(key: str) -> list[dict[str, Any]]:
        counter = Counter(item[key] for item in normalized)
        interaction_counter = Counter()
        for item in normalized:
            interaction_counter[item[key]] += int(item.get("interaction_cnt") or 0)
        total = sum(counter.values())
        return [
            {"label": label, "count": count, "rate": round(count * 100 / total, 1) if total else 0}
            for label, count in sorted(counter.items(), key=lambda item: (-item[1], -interaction_counter[item[0]], item[0]))
        ]

    target_distribution = distribution("target")
    dimension_distribution = distribution("dimension")
    result_distribution = distribution("result")
    pko_comment_count = len(normalized)
    def is_generic_target(target: str) -> bool:
        return target == "其他"

    def is_unknown_target(target: str) -> bool:
        return target.startswith("未标注") or any(token in target for token in ("鏈", "鐢", "诲", "儚", "涓", "寮", "姝", "璐"))

    generic_target_rows = [item for item in normalized if is_generic_target(item["target"])]
    explicit_target_rows = [item for item in normalized if not is_generic_target(item["target"]) and not is_unknown_target(item["target"])]

    def distribution_for_rows(items: list[dict[str, Any]], key: str, denominator: int | None = None) -> list[dict[str, Any]]:
        counter = Counter(item[key] for item in items)
        interaction_counter = Counter()
        for item in items:
            interaction_counter[item[key]] += int(item.get("interaction_cnt") or 0)
        total = denominator if denominator is not None else sum(counter.values())
        return [
            {"label": label, "count": count, "rate": round(count * 100 / total, 1) if total else 0}
            for label, count in sorted(counter.items(), key=lambda item: (-item[1], -interaction_counter[item[0]], item[0]))
        ]

    def result_bucket(value: str) -> str:
        if value in {"advantage", "本车优势", "优势"}:
            return "advantage"
        if value in {"disadvantage", "本车劣势", "劣势"}:
            return "disadvantage"
        if value in {"neutral", "中性对比", "中性"}:
            return "neutral"
        return "unclear"

    explicit_target_distribution = distribution_for_rows(explicit_target_rows, "target", pko_comment_count)
    dimension_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in normalized:
        dimension_groups[item["dimension"]].append(item)
    dimension_result_matrix = []
    for dimension, dimension_rows in sorted(dimension_groups.items(), key=lambda item: (-len(item[1]), item[0])):
        dimension_explicit_rows = [
            item
            for item in dimension_rows
            if not is_generic_target(item["target"]) and not is_unknown_target(item["target"])
        ]
        target_source = dimension_explicit_rows or dimension_rows
        top_target_for_dimension = distribution_for_rows(target_source, "target")[0]["label"] if target_source else None
        dimension_result_matrix.append(
            {
                "dimension": dimension,
                "total_count": len(dimension_rows),
                "advantage_count": sum(1 for item in dimension_rows if result_bucket(item["result"]) == "advantage"),
                "disadvantage_count": sum(1 for item in dimension_rows if result_bucket(item["result"]) == "disadvantage"),
                "neutral_count": sum(1 for item in dimension_rows if result_bucket(item["result"]) == "neutral"),
                "unclear_count": sum(1 for item in dimension_rows if result_bucket(item["result"]) == "unclear"),
                "top_target": top_target_for_dimension,
            }
        )
    top_explicit_target = explicit_target_distribution[0]["label"] if explicit_target_distribution else None

    def nonempty_string(value: Any) -> bool:
        return isinstance(value, str) and bool(value.strip())

    renderable_evidence = [
        item
        for item in normalized
        if nonempty_string(item.get("comment_id"))
        and nonempty_string(item.get("comment_text"))
    ]
    report_evidence = [
        {
            **item,
            "result_bucket": result_bucket(item["result"]),
        }
        for source, item in zip(rows, normalized)
        if nonempty_string(source.get("target"))
        and not source["target"].strip().startswith("未标注")
        and nonempty_string(source.get("dimension"))
        and not source["dimension"].strip().startswith("未标注")
        and nonempty_string(item.get("comment_id"))
        and nonempty_string(item.get("comment_text"))
    ]
    legacy_text_evidence = [
        item
        for item in normalized
        if (
            item.get("comment_id") is None
            or (
                isinstance(item.get("comment_id"), str)
                and not item["comment_id"].strip()
            )
        )
        and nonempty_string(item.get("comment_text"))
    ]

    def ordered_evidence(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        ordered = sorted(
            items,
            key=lambda item: (
                str(item.get("comment_id") or ""),
                str(item.get("comment_text") or ""),
            ),
        )
        ordered.sort(
            key=lambda item: str(item.get("published_at") or ""),
            reverse=True,
        )

        def interaction_count(item: dict[str, Any]) -> int:
            try:
                return int(item.get("interaction_cnt") or 0)
            except (TypeError, ValueError):
                return 0

        ordered.sort(key=interaction_count, reverse=True)
        return ordered

    evidence_comments = [
        *ordered_evidence(renderable_evidence),
        *ordered_evidence(legacy_text_evidence),
    ][:50]
    ordered_report_evidence = ordered_evidence(report_evidence)
    advantage_rows = [item for item in normalized if result_bucket(item["result"]) == "advantage"]
    disadvantage_rows = [item for item in normalized if result_bucket(item["result"]) == "disadvantage"]
    advantage_dimension = distribution_from_rows(advantage_rows, "dimension")[0]["label"] if advantage_rows else None
    disadvantage_dimension = distribution_from_rows(disadvantage_rows, "dimension")[0]["label"] if disadvantage_rows else None
    clear_result_count = len(advantage_rows) + len(disadvantage_rows)
    pko_comment_count = len(normalized)
    top_target = target_distribution[0]["label"] if target_distribution else None
    top_dimension = dimension_distribution[0]["label"] if dimension_distribution else None

    if pko_comment_count:
        explicit_clause = f"明确对比对象以「{top_explicit_target}」为主，" if top_explicit_target else "明确竞品对象不足，"
        conclusion = (
            f"PKO 对比评论共 {pko_comment_count} 条，{explicit_clause}"
            f"泛化对比 {len(generic_target_rows)} 条；"
            f"对比维度集中在「{top_dimension}」，优势集中在「{advantage_dimension or '暂无'}」，劣势集中在「{disadvantage_dimension or '暂无'}」。"
        )
    else:
        conclusion = "暂未解析到 PKO 对比评论。补入 comment_label_json.pko 后，这里会展示竞品对比位置。"
    return {
        "summary": {
            "pko_comment_count": pko_comment_count,
            "top_target": top_target,
            "top_explicit_target": top_explicit_target,
            "top_dimension": top_dimension,
            "advantage_dimension": advantage_dimension,
            "disadvantage_dimension": disadvantage_dimension,
            "clear_result_count": clear_result_count,
            "clear_result_rate": round(clear_result_count * 100 / pko_comment_count, 1) if pko_comment_count else 0,
            "explicit_target_count": len(explicit_target_rows),
            "explicit_target_rate": round(len(explicit_target_rows) * 100 / pko_comment_count, 1) if pko_comment_count else 0,
            "generic_target_count": len(generic_target_rows),
            "generic_target_rate": round(len(generic_target_rows) * 100 / pko_comment_count, 1) if pko_comment_count else 0,
            "rule_based_conclusion": conclusion,
        },
        "target_distribution": target_distribution,
        "explicit_target_distribution": explicit_target_distribution,
        "generic_target_summary": {
            "label": "其他对象",
            "count": len(generic_target_rows),
            "rate": round(len(generic_target_rows) * 100 / pko_comment_count, 1) if pko_comment_count else 0,
        },
        "dimension_distribution": dimension_distribution,
        "result_distribution": result_distribution,
        "dimension_result_matrix": dimension_result_matrix[:6],
        "evidence_total_count": len(renderable_evidence),
        "evidence_comments": evidence_comments[:50],
        "report_evidence_total_count": len(ordered_report_evidence),
        "report_evidence_comments": ordered_report_evidence[:50],
    }


def distribution_from_rows(rows: list[dict[str, Any]], key: str) -> list[dict[str, Any]]:
    counter = Counter(item[key] for item in rows)
    total = sum(counter.values())
    return [
        {"label": label, "count": count, "rate": round(count * 100 / total, 1) if total else 0}
        for label, count in sorted(counter.items(), key=lambda item: (-item[1], item[0]))
    ]
