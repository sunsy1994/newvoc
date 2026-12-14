from __future__ import annotations

import json
import subprocess


def sample_product_dashboard() -> dict:
    return {
        "event": {
            "event_id": "event_001",
            "event_name": "ID.AURA T6 launch",
            "brand_name": "FAW-Volkswagen",
            "model_name": "ID.AURA T6",
            "event_type": "new_launch",
            "event_status": "active",
            "start_time": "2026-05-10",
            "end_time": "2026-05-24",
        },
        "product_focus_story": {
            "summary": {
                "top_aspect": "外观",
                "aspect_count": 5,
                "total_mentions": 120,
                "rule_based_conclusion": "用户讨论集中在外观与价格。",
            },
            "aspects": [
                {
                    "aspect": "外观",
                    "comment_count": 48,
                    "mention_rate": 40.0,
                    "positive_rate": 72.9,
                    "negative_rate": 8.3,
                    "purchase_signal_rate": 18.8,
                    "evidence_comments": [{"comment_text": "这个外观确实好看", "interaction_cnt": 8}],
                },
                {
                    "aspect": "价格",
                    "comment_count": 30,
                    "mention_rate": 25.0,
                    "positive_rate": 10.0,
                    "negative_rate": 56.7,
                    "purchase_signal_rate": 12.0,
                    "evidence_comments": [{"comment_text": "价格如果再低一点就好了", "interaction_cnt": 6}],
                },
            ],
        },
        "product_opportunity_story": {
            "summary": {
                "surprise_point": "外观",
                "pain_point": "价格",
                "conversion_point": "品牌",
                "rule_based_conclusion": "外观可作为放大点，价格是主要异议。",
            },
            "surprise_points": [{"aspect": "外观", "opportunity_score": 38.2}],
            "pain_points": [{"aspect": "价格", "opportunity_score": 22.4}],
            "conversion_points": [{"aspect": "品牌", "opportunity_score": 14.1}],
        },
        "product_pko_story": {
            "summary": {
                "pko_comment_count": 22,
                "top_explicit_target": "ID.4",
                "top_dimension": "价格",
                "advantage_dimension": "外观",
                "disadvantage_dimension": "价格",
                "explicit_target_rate": 63.6,
                "clear_result_rate": 72.7,
                "rule_based_conclusion": "明确对比对象以 ID.4 为主，价格维度劣势更集中。",
            },
            "explicit_target_distribution": [{"label": "ID.4", "count": 8, "rate": 36.4}],
            "dimension_distribution": [{"label": "价格", "count": 10, "rate": 45.5}],
            "result_distribution": [
                {"label": "本车优势", "count": 7, "rate": 31.8},
                {"label": "本车劣势", "count": 9, "rate": 40.9},
            ],
            "dimension_result_matrix": [
                {
                    "dimension": "价格",
                    "total_count": 10,
                    "advantage_count": 1,
                    "disadvantage_count": 7,
                    "neutral_count": 2,
                    "top_target": "ID.4",
                }
            ],
            "evidence_comments": [
                {
                    "comment_id": "pko_001",
                    "target": "ID.4",
                    "dimension": "价格",
                    "result": "本车劣势",
                    "reason": "同价位配置感知不足",
                    "comment_text": "和ID.4比，价格没优势。",
                    "interaction_cnt": 9,
                    "published_at": "2026-05-20",
                }
            ],
        },
    }


def sample_product_storyline() -> dict:
    return {
        "headline": "用户讨论由外观吸引，价格比较形成主要分歧",
        "lead": "讨论先集中到外观，随后进入价格与竞品比较。",
        "chapters": [
            {"chapter_id": "focus", "title": "用户在关注什么", "conclusion": "外观最受关注", "body": "讨论集中在外观。", "metric_refs": ["product_focus.aspects"], "evidence_refs": []},
            {"chapter_id": "attitude", "title": "用户如何评价", "conclusion": "外观正向", "body": "价格负向更集中。", "metric_refs": ["product_opportunity.summary"], "evidence_refs": []},
            {"chapter_id": "comparison", "title": "用户在和谁比较", "conclusion": "主要比较 ID.4", "body": "价格是主要维度。", "metric_refs": ["pko.summary"], "evidence_refs": ["pko_001"]},
            {"chapter_id": "evidence", "title": "证据如何支撑", "conclusion": "原话支持上述判断", "body": "证据来自真实评论。", "metric_refs": [], "evidence_refs": ["pko_001"]},
        ],
    }


def test_build_product_report_context_keeps_product_story_sections() -> None:
    from app.services.report_agent import build_product_report_context

    context = build_product_report_context(sample_product_dashboard())

    assert context["event_overview"]["event_name"] == "ID.AURA T6 launch"
    assert context["product_focus"]["summary"]["top_aspect"] == "外观"
    assert context["product_opportunity"]["summary"]["pain_point"] == "价格"
    assert context["pko"]["summary"]["top_explicit_target"] == "ID.4"
    assert context["evidence_comments"][0]["comment_text"] == "和ID.4比，价格没优势。"


def test_product_storyline_keeps_only_fixed_real_references() -> None:
    from app.services.report_agent import (
        build_product_report_context,
        normalize_product_storyline,
    )

    context = build_product_report_context(sample_product_dashboard())
    raw = {
        "headline": "用户讨论由外观吸引，价格比较形成主要分歧",
        "lead": "讨论先集中到外观，随后进入价格与竞品比较。",
        "chapters": [
            {"chapter_id": "focus", "title": "用户在关注什么", "conclusion": "外观最受关注", "body": "讨论集中在外观。", "metric_refs": ["product_focus.aspects", "unknown.path"], "evidence_refs": []},
            {"chapter_id": "attitude", "title": "用户如何评价", "conclusion": "外观正向", "body": "价格负向更集中。", "metric_refs": ["product_opportunity.summary"], "evidence_refs": []},
            {"chapter_id": "comparison", "title": "用户在和谁比较", "conclusion": "主要比较 ID.4", "body": "价格是主要维度。", "metric_refs": ["pko.summary"], "evidence_refs": ["pko_001", "missing"]},
            {"chapter_id": "evidence", "title": "证据如何支撑", "conclusion": "原话支持上述判断", "body": "证据来自真实评论。", "metric_refs": [], "evidence_refs": ["pko_001"]},
        ],
    }

    storyline = normalize_product_storyline(raw, context)

    assert [item["chapter_id"] for item in storyline["chapters"]] == ["focus", "attitude", "comparison", "evidence"]
    assert storyline["chapters"][0]["metric_refs"] == ["product_focus.aspects"]
    assert storyline["chapters"][2]["evidence_refs"] == ["pko_001"]


def test_product_storyline_bounds_text_and_rejects_incomplete_chapters() -> None:
    from app.services.report_agent import (
        build_product_report_context,
        normalize_product_storyline,
    )

    context = build_product_report_context(sample_product_dashboard())
    chapters = [
        {
            "chapter_id": chapter_id,
            "title": "标题" * 61,
            "conclusion": "结论" * 241,
            "body": "正文" * 901,
            "metric_refs": [],
            "evidence_refs": [],
        }
        for chapter_id in ("focus", "attitude", "comparison", "evidence")
    ]

    storyline = normalize_product_storyline(
        {"headline": "标题" * 161, "lead": "导语" * 601, "chapters": chapters},
        context,
    )

    assert len(storyline["headline"]) == 160
    assert len(storyline["lead"]) == 600
    assert len(storyline["chapters"][0]["title"]) == 60
    assert len(storyline["chapters"][0]["conclusion"]) == 240
    assert len(storyline["chapters"][0]["body"]) == 900
    assert normalize_product_storyline({"chapters": chapters[:-1]}, context) is None


def test_product_storyline_rejects_blank_headline_and_lead_after_trimming() -> None:
    from app.services.report_agent import (
        build_product_report_context,
        normalize_product_storyline,
    )

    context = build_product_report_context(sample_product_dashboard())

    for field in ("headline", "lead"):
        raw = sample_product_storyline()
        raw[field] = " \n\t "

        assert normalize_product_storyline(raw, context) is None


def _product_cache_payload(*, sentiment_template: str, evidence_template: str) -> dict:
    sentiment_is_new = sentiment_template == "L15"
    evidence_is_new = evidence_template == "L6"
    return {
        "report_markdown": "# 历史产品报告",
        "report_narrative": {
            "headline": "历史标题",
            "executive_summary": "历史摘要",
            "section_insights": {
                "product_focus": "关注判断",
                "product_sentiment": "情感判断",
                "product_opportunity": "机会判断",
                "product_pko_relationships": "对比关系判断",
                "product_pko_results": "对比结果判断",
            },
            "data_notes": [],
        },
        "structured_report": {
            "charts": [
                {
                    "chart_id": "product-focus",
                    "template_id": "F5",
                    "title": "产品关注点",
                    "subtitle": "按提及占比展示",
                    "insight": "关注判断",
                    "source_label": "product_focus.aspects",
                    "data": [{"aspect": "外观", "mention_rate": 40}],
                    "meta": {},
                },
                {
                    "chart_id": "product-sentiment",
                    "template_id": sentiment_template,
                    "title": "产品点正负反馈",
                    "subtitle": "一格代表固定百分点 · 正向 / 中性 / 负向"
                    if sentiment_is_new
                    else "正向与负向反馈率",
                    "insight": "情感判断",
                    "source_label": "product_focus.aspects",
                    "data": [
                        {
                            "aspect": "外观",
                            "positive_rate": 70,
                            "neutral_rate": 10,
                            "negative_rate": 20,
                        }
                    ]
                    if sentiment_is_new
                    else [{"aspect": "外观", "positive_rate": 70, "negative_rate": 20}],
                    "meta": {},
                },
                {
                    "chart_id": "product-opportunity",
                    "template_id": "F5",
                    "title": "机会、风险与转化",
                    "subtitle": "系统计算的机会分",
                    "insight": "机会判断",
                    "source_label": "product_opportunity",
                    "data": [{"aspect": "外观", "opportunity_score": 30}],
                    "meta": {},
                },
                {
                    "chart_id": "product-pko-evidence",
                    "template_id": evidence_template,
                    "title": "用户反馈构成" if evidence_is_new else "PKO 车系与对比维度",
                    "subtitle": "中心为产品点 · 气泡面积代表真实对比次数"
                    if evidence_is_new
                    else "每条线对应一条真实评论",
                    "insight": "对比关系判断",
                    "source_label": "pko.evidence_comments",
                    "data": [
                        {
                            "comment_id": "pko-001",
                            "comment_text": "外观比竞品更协调",
                            "dimension": "外观",
                            "target": "竞品A",
                            "result_bucket": "advantage",
                        }
                    ],
                    "meta": {"displayed_count": 1, "total_count": 1, "unit": "条对比评论"},
                },
                {
                    "chart_id": "product-pko-matrix",
                    "template_id": "F7",
                    "title": "PKO 维度结果明细",
                    "subtitle": "优势、劣势与中性结果",
                    "insight": "对比结果判断",
                    "source_label": "pko.dimension_result_matrix",
                    "data": [{"dimension": "外观", "advantage_count": 1}],
                    "meta": {},
                },
            ]
        },
    }


def _current_product_cache_payload() -> dict:
    payload = _product_cache_payload(sentiment_template="L15", evidence_template="L6")
    current_contract = (
        ("P1", "提及占比与反馈质量"),
        ("P2", "正向 / 中性 / 负向连续构成"),
        ("P3", "基于系统机会分归类"),
        ("L6", "中心为产品点 · 气泡面积代表真实对比次数"),
        ("P4", "各产品维度的对比结果构成"),
    )
    for chart, (template_id, subtitle) in zip(
        payload["structured_report"]["charts"], current_contract
    ):
        chart["template_id"] = template_id
        chart["subtitle"] = subtitle
    payload["structured_report"]["charts"][2]["title"] = "机会、风险与惊喜"
    return payload


def test_product_v2_cache_remains_readable_without_storyline() -> None:
    from app.services.report_agent import (
        normalize_cached_report_summary,
    )

    new_payload = _product_cache_payload(sentiment_template="L15", evidence_template="L6")
    legacy_payload = _product_cache_payload(sentiment_template="F6", evidence_template="L12")

    assert normalize_cached_report_summary(
        new_payload, "product_report_summary_v2"
    )["structured_report"]["charts"] == new_payload["structured_report"]["charts"]
    assert normalize_cached_report_summary(
        legacy_payload, "product_report_summary_v2"
    )["structured_report"]["charts"] == legacy_payload["structured_report"]["charts"]
    assert "storyline" not in normalize_cached_report_summary(
        new_payload, "product_report_summary_v2"
    )["report_narrative"]


def test_product_cache_rejects_mixed_visual_contract() -> None:
    from app.services.report_agent import (
        DEFAULT_PRODUCT_REPORT_PROMPT_VERSION,
        normalize_cached_report_summary,
    )

    payload = _product_cache_payload(sentiment_template="L15", evidence_template="L12")

    assert normalize_cached_report_summary(payload, DEFAULT_PRODUCT_REPORT_PROMPT_VERSION) == {
        "report_markdown": "# 历史产品报告",
        "data_notes": [],
    }


def test_zero_data_product_cache_strips_storyline() -> None:
    from app.services.report_agent import (
        DEFAULT_PRODUCT_REPORT_PROMPT_VERSION,
        normalize_cached_report_summary,
    )

    payload = _current_product_cache_payload()
    payload["report_narrative"]["storyline"] = sample_product_storyline()
    for chart in payload["structured_report"]["charts"]:
        chart["data"] = []
        chart["meta"] = {"empty_reason": "暂无可用数据"}
    payload["structured_report"]["charts"][3]["meta"] = {
        "displayed_count": 0,
        "empty_reason": "暂无可用数据",
        "total_count": 0,
        "unit": "条对比评论",
    }

    normalized = normalize_cached_report_summary(
        payload,
        DEFAULT_PRODUCT_REPORT_PROMPT_VERSION,
    )

    assert "storyline" not in normalized["report_narrative"]


def test_product_pko_real_report_path_keeps_up_to_fifty_renderable_records() -> None:
    from app.services.event_voc_insights import build_product_pko_story
    from app.services.report_agent import build_product_report_context
    from app.services.report_visuals import build_product_report_charts

    rows = [
        {
            "comment_id": f"pko-{index:03d}",
            "target": f"竞品{index % 9}",
            "dimension": "空间",
            "result": "本车优势",
            "comment_text": f"真实评论 {index}",
            "interaction_cnt": 100 - index,
            "published_at": f"2026-07-{(index % 28) + 1:02d}",
        }
        for index in range(60)
    ]
    story = build_product_pko_story(rows)
    context = build_product_report_context({"product_pko_story": story})
    chart = build_product_report_charts(context)[3]

    assert len(story["evidence_comments"]) == 50
    assert story["evidence_total_count"] == 60
    assert len(context["pko"]["evidence_comments"]) == 50
    assert context["pko"]["evidence_total_count"] == 60
    assert len(context["evidence_comments"]) == 50
    assert len(chart["data"]) == 50
    assert chart["meta"] == {
        "displayed_count": 50,
        "total_count": 60,
        "unit": "条对比评论",
    }


def test_legacy_product_pko_context_uses_only_safe_unpolluted_authoritative_total() -> None:
    from app.services.report_agent import build_product_report_context
    from app.services.report_visuals import MAX_SAFE_INTEGER, build_product_report_charts

    retained = [
        {
            "comment_id": f"legacy-{index:03d}",
            "target": "竞品A",
            "dimension": "空间",
            "result": "本车优势",
            "comment_text": f"历史真实评论 {index}",
            "interaction_cnt": 100 - index,
        }
        for index in range(50)
    ]

    def l6_meta(evidence_comments, evidence_total_count):
        context = build_product_report_context(
            {
                "product_pko_story": {
                    "evidence_comments": evidence_comments,
                    "evidence_total_count": evidence_total_count,
                }
            }
        )
        return context["pko"]["evidence_total_count"], build_product_report_charts(context)[3]["meta"]

    assert l6_meta(retained, 60) == (
        60,
        {"displayed_count": 50, "total_count": 60, "unit": "条对比评论"},
    )
    for invalid_total in (True, 49, MAX_SAFE_INTEGER + 1):
        assert l6_meta(retained, invalid_total) == (
            50,
            {"displayed_count": 50, "total_count": 50, "unit": "条对比评论"},
        )

    polluted = [
        *retained,
        {
            "comment_id": "legacy-placeholder",
            "target": "未标注对比对象",
            "dimension": "空间",
            "result": "本车优势",
            "comment_text": "旧数据占位行",
        },
    ]
    assert l6_meta(polluted, 60) == (
        50,
        {"displayed_count": 50, "total_count": 50, "unit": "条对比评论"},
    )


def test_product_report_story_context_builder_excludes_placeholder_pko_and_keeps_real_rows() -> None:
    from app.services.event_voc_insights import build_product_pko_story
    from app.services.report_agent import build_product_report_context
    from app.services.report_visuals import build_product_report_charts

    placeholder_rows = [
        {
            "comment_id": "missing-target",
            "target": "",
            "dimension": "外观",
            "result": "本车优势",
            "comment_text": "有维度但没有真实对象",
            "interaction_cnt": 99,
        },
        {
            "comment_id": "missing-dimension",
            "target": "竞品A",
            "dimension": None,
            "result": "本车劣势",
            "comment_text": "有对象但没有真实维度",
            "interaction_cnt": 98,
        },
    ]
    placeholder_story = build_product_pko_story(placeholder_rows)
    placeholder_chart = build_product_report_charts(
        build_product_report_context({"product_pko_story": placeholder_story})
    )[3]

    assert {row["target"] for row in placeholder_story["evidence_comments"]} == {
        "未标注对比对象",
        "竞品A",
    }
    assert placeholder_chart["data"] == []
    assert placeholder_chart["meta"] == {
        "displayed_count": 0,
        "total_count": 0,
        "unit": "条对比评论",
        "empty_reason": "暂无可用数据",
    }

    real_rows = [
        {
            "comment_id": "advantage",
            "target": "竞品A",
            "dimension": "外观",
            "result": "本车优势",
            "comment_text": "外观更协调",
            "interaction_cnt": 10,
        },
        {
            "comment_id": "disadvantage",
            "target": "竞品B",
            "dimension": "空间",
            "result": "本车劣势",
            "comment_text": "后排空间偏小",
            "interaction_cnt": 9,
        },
        {
            "comment_id": "neutral",
            "target": "竞品C",
            "dimension": "价格",
            "result": "中性对比",
            "comment_text": "价格接近",
            "interaction_cnt": 8,
        },
    ]
    mixed_story = build_product_pko_story([*placeholder_rows, *real_rows])
    mixed_chart = build_product_report_charts(
        build_product_report_context({"product_pko_story": mixed_story})
    )[3]

    assert [row["comment_id"] for row in mixed_chart["data"]] == [
        "advantage",
        "disadvantage",
        "neutral",
    ]
    assert [row["result_bucket"] for row in mixed_chart["data"]] == [
        "advantage",
        "disadvantage",
        "neutral",
    ]
    assert mixed_chart["meta"] == {
        "displayed_count": 3,
        "total_count": 3,
        "unit": "条对比评论",
    }


def test_raw_placeholder_pko_values_do_not_inflate_strict_total_or_break_structured_cache() -> None:
    from app.services.event_voc_insights import build_product_pko_story
    from app.services.report_agent import (
        DEFAULT_PRODUCT_REPORT_PROMPT_VERSION,
        PRODUCT_REPORT_CHART_SECTIONS,
        PRODUCT_REPORT_SECTION_CODES,
        _product_fallback_insights,
        build_product_report_context,
        build_report_summary,
        normalize_cached_report_summary,
    )
    from app.services.report_visuals import build_product_report_charts

    story = build_product_pko_story(
        [
            {
                "comment_id": "raw-placeholder-target",
                "target": "未标注对比对象",
                "dimension": "空间",
                "result": "本车优势",
                "comment_text": "原始对象就是占位值",
                "interaction_cnt": 10,
            },
            {
                "comment_id": "raw-placeholder-dimension",
                "target": "竞品A",
                "dimension": "未标注维度",
                "result": "本车劣势",
                "comment_text": "原始维度就是占位值",
                "interaction_cnt": 9,
            },
        ]
    )
    context = build_product_report_context({"product_pko_story": story})
    charts = build_product_report_charts(context)
    l6_chart = charts[3]

    assert [row["comment_id"] for row in story["evidence_comments"]] == [
        "raw-placeholder-target",
        "raw-placeholder-dimension",
    ]
    assert story["report_evidence_comments"] == []
    assert story["report_evidence_total_count"] == 0
    assert l6_chart["data"] == []
    assert l6_chart["meta"] == {
        "displayed_count": 0,
        "total_count": 0,
        "unit": "条对比评论",
        "empty_reason": "暂无可用数据",
    }

    summary = build_report_summary(
        {},
        charts,
        PRODUCT_REPORT_SECTION_CODES,
        _product_fallback_insights(context),
        PRODUCT_REPORT_CHART_SECTIONS,
    )
    cached = normalize_cached_report_summary(
        {**summary, "report_markdown": "# 不应回退"},
        DEFAULT_PRODUCT_REPORT_PROMPT_VERSION,
    )
    assert cached["structured_report"]["charts"][3]["meta"] == l6_chart["meta"]


def test_product_pko_story_preserves_all_supported_result_aliases_as_canonical_buckets() -> None:
    from app.services.event_voc_insights import build_product_pko_story
    from app.services.report_agent import build_product_report_context
    from app.services.report_visuals import build_product_report_charts

    aliases = [
        ("本车优势", "advantage"),
        ("优势", "advantage"),
        ("advantage", "advantage"),
        ("本车劣势", "disadvantage"),
        ("劣势", "disadvantage"),
        ("disadvantage", "disadvantage"),
        ("中性对比", "neutral"),
        ("中性", "neutral"),
        ("neutral", "neutral"),
        ("unclear", "unclear"),
    ]
    rows = [
        {
            "comment_id": f"alias-{index:02d}",
            "target": "竞品A",
            "dimension": "空间",
            "result": alias,
            "comment_text": f"结果别名 {alias}",
            "interaction_cnt": 100 - index,
        }
        for index, (alias, _) in enumerate(aliases)
    ]

    story = build_product_pko_story(rows)
    chart = build_product_report_charts(
        build_product_report_context({"product_pko_story": story})
    )[3]

    assert [row["result_bucket"] for row in story["report_evidence_comments"]] == [
        bucket for _, bucket in aliases
    ]
    assert [row["result_bucket"] for row in chart["data"]] == [
        bucket for _, bucket in aliases
    ]


def test_l15_builder_cache_and_real_frontend_share_normalized_three_rate_contract() -> None:
    from app.services.report_agent import (
        DEFAULT_PRODUCT_REPORT_PROMPT_VERSION,
        normalize_cached_report_summary,
    )
    from app.services.report_visuals import build_product_report_charts

    charts = build_product_report_charts(
        {
            "product_focus": {
                "aspects": [
                    {"aspect": "外观", "mention_rate": 40, "positive_rate": 80, "negative_rate": 40},
                    {"aspect": "空间", "mention_rate": 30, "positive_rate": 150, "negative_rate": 20},
                    {"aspect": "缺失", "mention_rate": 20, "positive_rate": 50},
                    {"aspect": "异常", "mention_rate": 10, "positive_rate": float("nan"), "negative_rate": 10},
                ]
            }
        }
    )
    l15_chart = charts[1]

    assert l15_chart["data"] == [
        {
            "aspect": "外观",
            "mention_rate": 40,
            "positive_rate": 66.67,
            "neutral_rate": 0.0,
            "negative_rate": 33.33,
        },
        {
            "aspect": "空间",
            "mention_rate": 30,
            "positive_rate": 83.33,
            "neutral_rate": 0.0,
            "negative_rate": 16.67,
        },
    ]

    payload = _current_product_cache_payload()
    payload["structured_report"]["charts"][1] = l15_chart
    cached = normalize_cached_report_summary(
        payload,
        DEFAULT_PRODUCT_REPORT_PROMPT_VERSION,
    )
    cached_l15_data = cached["structured_report"]["charts"][1]["data"]
    assert cached_l15_data == l15_chart["data"]

    frontend_script = r"""
const fs = require("fs");
const path = require("path");
const base = path.resolve("frontend");
const ts = require(path.join(base, "node_modules", "typescript"));
const React = require(path.join(base, "node_modules", "react"));
const jsxRuntime = require(path.join(base, "node_modules", "react", "jsx-runtime"));
const ReactDOMServer = require(path.join(base, "node_modules", "react-dom", "server"));
const theme = { reportChartTheme: {
  primary: "primary", secondary: "secondary", ink: "ink", body: "body",
  muted: "muted", border: "border", panel: "panel", white: "white",
} };
function load(relativePath, stubs) {
  const output = ts.transpileModule(
    fs.readFileSync(path.join(base, relativePath), "utf8"),
    { compilerOptions: {
      module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2017,
      jsx: ts.JsxEmit.ReactJSX, esModuleInterop: true,
    } },
  ).outputText;
  const loaded = { exports: {} };
  new Function("require", "module", "exports", output)(
    (id) => id === "react" ? React : id === "react/jsx-runtime" ? jsxRuntime : stubs[id],
    loaded,
    loaded.exports,
  );
  return loaded.exports;
}
const shell = load("src/components/voc/report-visuals/ReportVisualShell.tsx", {
  "./chartTheme": theme,
});
const chartModule = load("src/components/voc/report-visuals/ProductCharts.tsx", {
  "./chartTheme": theme,
  "./ReportVisualShell": shell,
});
const data = JSON.parse(process.argv[1]);
const markup = ReactDOMServer.renderToStaticMarkup(React.createElement(
  chartModule.P2SentimentStack,
  { chart: {
    chart_id: "product-sentiment", template_id: "P2", title: "产品点正负反馈",
    subtitle: "三率", insight: "一致", source_label: "product_focus.aspects",
    data, meta: {},
 } },
));
process.stdout.write(JSON.stringify({ markup }));
"""
    completed = subprocess.run(
        ["node", "-e", frontend_script, json.dumps(cached_l15_data, ensure_ascii=False)],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert completed.returncode == 0, completed.stderr
    frontend = json.loads(completed.stdout)
    assert all(rate in frontend["markup"] for rate in ["66.67%", "33.33%", "83.33%", "16.67%"])
    assert "data-product-sentiment-stack" in frontend["markup"]
    assert "<line" not in frontend["markup"]


def test_product_pko_story_caps_after_removing_unrenderable_records() -> None:
    from app.services.event_voc_insights import build_product_pko_story

    invalid = [
        {
            "comment_id": f"invalid-{index:03d}",
            "target": "竞品A",
            "dimension": "空间",
            "result": "本车优势",
            "comment_text": "",
            "interaction_cnt": 200 - index,
        }
        for index in range(12)
    ]
    valid = [
        {
            "comment_id": f"valid-{index:03d}",
            "target": "竞品A",
            "dimension": "空间",
            "result": "本车优势",
            "comment_text": f"真实评论 {index}",
            "interaction_cnt": 100 - index,
        }
        for index in range(55)
    ]

    evidence = build_product_pko_story([*invalid, *valid])["evidence_comments"]

    assert len(evidence) == 50
    assert all(row["comment_id"].startswith("valid-") for row in evidence)


def test_product_pko_story_filters_malformed_high_interaction_records_before_top_fifty() -> None:
    from app.services.event_voc_insights import build_product_pko_story

    malformed = [
        {
            "comment_id": {"bad": index},
            "target": "畸形对象",
            "dimension": "空间",
            "result": "本车优势",
            "comment_text": {"bad": index},
            "interaction_cnt": 1000 - index,
        }
        for index in range(60)
    ]
    valid = [
        {
            "comment_id": f"valid-{index:03d}",
            "target": "真实竞品",
            "dimension": "空间",
            "result": "本车优势",
            "comment_text": f"真实评论 {index}",
            "interaction_cnt": 100 - index,
        }
        for index in range(55)
    ]

    evidence = build_product_pko_story([*malformed, *valid])["evidence_comments"]

    assert len(evidence) == 50
    assert [row["comment_id"] for row in evidence] == [
        f"valid-{index:03d}" for index in range(50)
    ]


def test_product_report_pko_uses_deterministic_top_fifty_not_target_diversity() -> None:
    from app.services.event_voc_insights import build_product_pko_story
    from app.services.report_agent import build_product_report_context

    high_interaction = [
        {
            "comment_id": f"high-{index:03d}",
            "target": "高频竞品",
            "dimension": "空间",
            "result": "本车优势",
            "comment_text": f"高互动评论 {index}",
            "interaction_cnt": 200 - index,
            "published_at": "2026-07-20",
        }
        for index in range(50)
    ]
    long_tail = [
        {
            "comment_id": f"tail-{index:03d}",
            "target": f"长尾竞品 {index}",
            "dimension": "空间",
            "result": "中性对比",
            "comment_text": f"低互动评论 {index}",
            "interaction_cnt": 100 - index,
            "published_at": "2026-07-19",
        }
        for index in range(50)
    ]

    story = build_product_pko_story([*high_interaction, *long_tail])
    context = build_product_report_context({"product_pko_story": story})

    assert [row["comment_id"] for row in context["pko"]["evidence_comments"]] == [
        f"high-{index:03d}" for index in range(50)
    ]


def test_render_product_report_prompt_injects_json_context() -> None:
    from app.services.report_agent import render_product_report_prompt

    prompt = render_product_report_prompt(
        "Summarize product VOC.\nInput:\n{{product_context_json}}",
        {"product_focus": {"summary": {"top_aspect": "外观"}}},
    )

    assert "{{product_context_json}}" not in prompt
    assert '"top_aspect": "外观"' in prompt
    assert "只使用给定信息" in prompt


def test_run_product_report_agent_attaches_storyline_and_keeps_chart_insights(monkeypatch) -> None:
    from app.services import report_agent

    captured = {}
    monkeypatch.setattr(report_agent, "get_voc_event_product_dashboard", lambda event_id, database_url=None: sample_product_dashboard())
    monkeypatch.setattr(
        report_agent,
        "get_runtime_ai_config",
        lambda database_url=None: {
            "base_url": "https://llm.example/v1",
            "api_key": "secret",
            "model_name": "report-model",
            "timeout_seconds": 30,
        },
    )
    monkeypatch.setattr(
        report_agent,
        "get_default_prompt_template",
        lambda scene, database_url=None: {
            "prompt_version": "product_report_v2",
            "prompt_content": (
                '{"headline":"","executive_summary":"","section_insights":'
                '{"product_focus":"","product_sentiment":"","product_opportunity":"",'
                '"product_pko_relationships":"","product_pko_results":""},'
                '"data_notes":[]}\n{{product_context_json}}'
            ),
        },
    )

    def fake_call(prompt, *, base_url, api_key, model, timeout_seconds):
        captured.update({"prompt": prompt, "base_url": base_url, "model": model})
        return {
            "headline": "产品测试标题",
            "executive_summary": "产品测试摘要",
            "section_insights": {
                "product_focus": "关注判断",
                "product_sentiment": " ",
                "product_opportunity": "机会判断",
                "product_pko_relationships": "对比关系判断",
                "product_pko_results": "对比结果判断",
            },
            "data_notes": ["产品数据说明"],
            "storyline": {
                "headline": "从外观关注走向价格比较",
                "lead": "用户讨论先聚焦外观，再进入价格与竞品比较。",
                "chapters": [
                    {
                        "chapter_id": "focus",
                        "title": "用户在关注什么",
                        "conclusion": "外观最受关注",
                        "body": "讨论集中在外观。",
                        "metric_refs": ["product_focus.aspects"],
                        "evidence_refs": [],
                    },
                    {
                        "chapter_id": "attitude",
                        "title": "用户如何评价",
                        "conclusion": "外观正向、价格负向",
                        "body": "反馈态度存在分化。",
                        "metric_refs": ["product_opportunity.summary"],
                        "evidence_refs": [],
                    },
                    {
                        "chapter_id": "comparison",
                        "title": "用户在和谁比较",
                        "conclusion": "主要比较 ID.4",
                        "body": "价格是主要比较维度。",
                        "metric_refs": ["pko.summary"],
                        "evidence_refs": ["pko_001"],
                    },
                    {
                        "chapter_id": "evidence",
                        "title": "证据如何支撑",
                        "conclusion": "真实评论支持判断",
                        "body": "证据来自有效评论。",
                        "metric_refs": [],
                        "evidence_refs": ["pko_001"],
                    },
                ],
            },
            "structured_report": {
                "charts": [{"chart_id": "llm-chart", "template_id": "F3", "data": [{"value": 999}]}],
            },
        }

    monkeypatch.setattr(report_agent, "call_openai_compatible_json", fake_call)
    monkeypatch.setattr(report_agent, "save_product_report_agent_result", lambda result, database_url=None: result)

    result = report_agent.run_product_report_agent("event_001")

    assert result["event_id"] == "event_001"
    assert result["prompt_version"] == "product_report_v2"
    narrative = result["summary"]["report_narrative"]
    assert "storyline" in narrative
    assert [chapter["chapter_id"] for chapter in narrative["storyline"]["chapters"]] == [
        "focus",
        "attitude",
        "comparison",
        "evidence",
    ]
    assert narrative["section_insights"]["product_focus"] == "关注判断"
    assert narrative["section_insights"]["product_sentiment"] == "用户讨论集中在外观与价格。"
    charts = result["summary"]["structured_report"]["charts"]
    assert [chart["template_id"] for chart in charts] == ["P1", "P2", "P3", "L6", "P4"]
    assert [chart["insight"] for chart in charts] == ["关注判断", "用户讨论集中在外观与价格。", "机会判断", "对比关系判断", "对比结果判断"]
    assert charts[0]["data"] == result["context"]["product_focus"]["aspects"]
    assert charts[3]["data"][0]["comment_id"] == "pko_001"
    assert all(chart["chart_id"] != "llm-chart" for chart in charts)
    assert result["context"]["product_focus"]["summary"]["top_aspect"] == "外观"
    assert "ID.AURA T6 launch" in result["rendered_prompt"]
    assert captured["base_url"] == "https://llm.example/v1"
    assert captured["model"] == "report-model"


def test_run_product_report_agent_does_not_attach_storyline_without_renderable_charts(monkeypatch) -> None:
    from app.services import report_agent

    dashboard = {
        "event": sample_product_dashboard()["event"],
        "product_focus_story": {},
        "product_opportunity_story": {},
        "product_pko_story": {},
    }
    monkeypatch.setattr(
        report_agent,
        "get_voc_event_product_dashboard",
        lambda event_id, database_url=None: dashboard,
    )
    monkeypatch.setattr(
        report_agent,
        "resolve_product_report_prompt",
        lambda database_url=None: ("{{product_context_json}}", "product_report_summary_v3"),
    )
    monkeypatch.setattr(
        report_agent,
        "resolve_runtime_config",
        lambda *args, **kwargs: ("https://llm.example/v1", "secret", "model", 30),
    )
    monkeypatch.setattr(
        report_agent,
        "call_openai_compatible_json",
        lambda *args, **kwargs: {
            "headline": "不应使用的标题",
            "executive_summary": "不应使用的摘要",
            "section_insights": {},
            "data_notes": [],
            "storyline": sample_product_storyline(),
        },
    )
    monkeypatch.setattr(
        report_agent,
        "save_product_report_agent_result",
        lambda result, database_url=None: result,
    )

    result = report_agent.run_product_report_agent("event_001")

    assert result["summary"]["report_narrative"]["headline"] == report_agent.EMPTY_REPORT_HEADLINE
    assert "storyline" not in result["summary"]["report_narrative"]


def test_product_report_agent_api_runs_and_reads_latest(admin_session, tmp_path, monkeypatch) -> None:
    from fastapi.testclient import TestClient

    from app.main import create_app

    def fake_run(event_id, **kwargs):
        return {
            "event_id": event_id,
            "prompt_version": "product_report_v1",
            "summary": {"report_markdown": "# Product Report", "data_notes": []},
            "context": {"product_focus": {"summary": {"top_aspect": "外观"}}},
            "rendered_prompt": "Product report",
        }

    def fake_latest(event_id, **kwargs):
        return {
            "event_id": event_id,
            "prompt_version": "product_report_v1",
            "generated_at": "2026-06-23T10:00:00",
            "summary": {"report_markdown": "# Cached Product Report", "data_notes": []},
            "context": {"product_focus": {"summary": {"top_aspect": "外观"}}},
            "rendered_prompt": "Cached product report",
        }

    monkeypatch.setattr("app.routers.reports.run_product_report_agent", fake_run)
    monkeypatch.setattr("app.routers.reports.get_latest_product_report_agent_result", fake_latest)
    client = TestClient(create_app(tasks_dir=tmp_path / "tasks"))

    run_response = client.post("/api/voc/events/event_001/product/report-agent/run")
    latest_response = client.get("/api/voc/events/event_001/product/report-agent/latest")

    assert run_response.status_code == 200
    assert run_response.json()["summary"]["report_markdown"] == "# Product Report"
    assert latest_response.status_code == 200
    assert latest_response.json()["summary"]["report_markdown"] == "# Cached Product Report"


def test_product_report_agent_api_returns_404_without_cached_summary(admin_session, tmp_path, monkeypatch) -> None:
    from fastapi.testclient import TestClient

    from app.main import create_app

    monkeypatch.setattr("app.routers.reports.get_latest_product_report_agent_result", lambda event_id, **kwargs: None)
    client = TestClient(create_app(tasks_dir=tmp_path / "tasks"))

    response = client.get("/api/voc/events/event_001/product/report-agent/latest")

    assert response.status_code == 404
