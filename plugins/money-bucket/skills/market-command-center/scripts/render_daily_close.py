#!/usr/bin/env python3
"""Render one self-contained A-share daily close command HTML from JSON."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urlparse


ALLOWED_TONES = {"positive", "neutral", "warning", "negative", "info"}
STATE_FIELDS = (
    ("regime", "市场阶段"),
    ("sentiment", "情绪周期"),
    ("market_mode", "资金模式"),
    ("risk", "风险温度"),
)


def esc(value: Any, fallback: str = "—") -> str:
    text = fallback if value is None or value == "" else str(value)
    return html.escape(text, quote=True)


def tone(value: Any) -> str:
    value = str(value or "neutral")
    return value if value in ALLOWED_TONES else "neutral"


def items(value: Any, limit: Optional[int] = None) -> list[Any]:
    if not isinstance(value, list):
        return []
    return value[:limit] if limit is not None else value


def require_report(report: dict[str, Any]) -> None:
    required = ("date", "generated_at", "data_as_of", "headline")
    missing = [key for key in required if not report.get(key)]
    for key, _ in STATE_FIELDS:
        state = report.get(key)
        if not isinstance(state, dict) or not state.get("label"):
            missing.append(f"{key}.label")
    if missing:
        raise ValueError("missing required fields: " + ", ".join(missing))


def render_states(report: dict[str, Any]) -> str:
    cards = []
    for key, label in STATE_FIELDS:
        state = report[key]
        confidence = state.get("confidence")
        confidence_line = (
            f'<div class="confidence">置信度：{esc(confidence)}</div>'
            if confidence
            else ""
        )
        cards.append(
            f'<article class="state"><div class="label">{esc(label)}</div>'
            f'<div class="state-value {tone(state.get("tone"))}">{esc(state.get("label"))}</div>'
            f"{confidence_line}</article>"
        )
    return "".join(cards)


def render_metrics(report: dict[str, Any]) -> str:
    cards = []
    for metric in items(report.get("metrics"), 8):
        if not isinstance(metric, dict):
            continue
        source = metric.get("source")
        cards.append(
            '<article class="metric">'
            f'<div class="label">{esc(metric.get("label"))}</div>'
            f'<div class="metric-value">{esc(metric.get("value"))}</div>'
            f'<div class="metric-delta {tone(metric.get("tone"))}">{esc(metric.get("delta"))}</div>'
            + (f'<div class="metric-source">{esc(source)}</div>' if source else "")
            + "</article>"
        )
    return "".join(cards) or '<p class="empty">核心市场数据暂不完整。</p>'


def fact(label: str, value: Any) -> str:
    return f"<dt>{esc(label)}</dt><dd>{esc(value)}</dd>"


def render_sectors(report: dict[str, Any]) -> str:
    cards = []
    for sector in items(report.get("sectors")):
        if not isinstance(sector, dict):
            continue
        cards.append(
            '<article class="sector">'
            '<div class="sector-top">'
            f'<div class="sector-name">{esc(sector.get("name"))}</div>'
            f'<span class="pill {tone(sector.get("tone"))}">{esc(sector.get("stage"))}</span>'
            '</div><dl class="facts">'
            + fact("相对强度", sector.get("strength"))
            + fact("板块宽度", sector.get("breadth"))
            + fact("核心/梯队", sector.get("leaders"))
            + fact("支持证据", sector.get("evidence"))
            + fact("反向证据", sector.get("counter"))
            + fact("次日确认", sector.get("trigger"))
            + fact("失效条件", sector.get("invalidation"))
            + "</dl></article>"
        )
    return "".join(cards) or '<p class="empty">板块数据不足，今日不做主升或接力认定。</p>'


def render_scenarios(report: dict[str, Any]) -> str:
    cards = []
    for scenario in items(report.get("scenarios"), 3):
        if not isinstance(scenario, dict):
            continue
        cards.append(
            f'<article class="scenario {tone(scenario.get("tone"))}">'
            f'<h3>{esc(scenario.get("title"))}</h3>'
            f'<p><strong>触发：</strong>{esc(scenario.get("condition"))}</p>'
            f'<p><strong>应对：</strong>{esc(scenario.get("stance"))}</p>'
            f'<p><strong>失效：</strong>{esc(scenario.get("invalidation"))}</p>'
            "</article>"
        )
    return "".join(cards) or '<p class="empty">关键数据不足，次日只观察，不预设方向。</p>'


def render_list(values: Any, css_class: str = "plain-list") -> str:
    rows = [f"<li>{esc(value)}</li>" for value in items(values, 8) if value]
    return f'<ul class="{css_class}">' + "".join(rows) + "</ul>" if rows else '<p class="empty">无</p>'


def render_position(report: dict[str, Any]) -> str:
    position = report.get("position") if isinstance(report.get("position"), dict) else {}
    return (
        '<article class="position">'
        '<div class="position-top">'
        f'<div><div class="label">今日倾向</div><div class="position-value">{esc(position.get("stance"), "无法确认")}</div></div>'
        f'<span class="pill info">最大风险仓位 {esc(position.get("max_risk"), "无法确认")}</span>'
        '</div>'
        f'<p class="position-reason">{esc(position.get("reason"), "缺少最新仓位或纪律数据，保持保守。")}</p>'
        + render_list(position.get("actions"), "actions")
        + "</article>"
    )


def safe_url(value: Any) -> Optional[str]:
    if not isinstance(value, str):
        return None
    parsed = urlparse(value)
    return value if parsed.scheme in {"http", "https"} and parsed.netloc else None


def render_sources(report: dict[str, Any]) -> str:
    rows = []
    for source in items(report.get("sources"), 12):
        if not isinstance(source, dict):
            continue
        label = esc(source.get("label"))
        as_of = f' · {esc(source.get("as_of"))}' if source.get("as_of") else ""
        url = safe_url(source.get("url"))
        if url:
            rows.append(f'<a class="source" href="{esc(url)}" target="_blank" rel="noreferrer">{label}{as_of}</a>')
        else:
            rows.append(f'<span class="source">{label}{as_of}</span>')
    return "".join(rows) or '<span class="source">未提供可核验来源</span>'


def render_body(report: dict[str, Any]) -> str:
    title = report.get("title") or "A股每日收盘总控"
    return f"""
    <header class="hero">
      <p class="eyebrow">DAILY MARKET COMMAND · {esc(report.get('date'))}</p>
      <h1>{esc(title)}</h1>
      <div class="meta"><span>数据：{esc(report.get('data_as_of'))}</span><span>生成：{esc(report.get('generated_at'))}</span></div>
      <div class="headline">{esc(report.get('headline'))}</div>
      <div class="state-grid">{render_states(report)}</div>
    </header>

    <section>
      <div class="section-head"><h2>核心市场数据</h2><span class="section-note">同口径对比，避免混用盘中与收盘值</span></div>
      <div class="metric-grid">{render_metrics(report)}</div>
    </section>

    <section>
      <div class="section-head"><h2>板块阶段</h2><span class="section-note">共{sum(isinstance(sector, dict) for sector in items(report.get('sectors')))}个 · 当前信号，可直接跳转，不是强制状态机</span></div>
      <div class="sector-grid">{render_sectors(report)}</div>
    </section>

    <section>
      <div class="section-head"><h2>次日情景</h2><span class="section-note">只在触发条件成立后执行</span></div>
      <div class="scenario-grid">{render_scenarios(report)}</div>
    </section>

    <section>
      <div class="section-head"><h2>Yu 仓位倾向</h2><span class="section-note">风险总开关，不替代个股判断</span></div>
      {render_position(report)}
    </section>

    <section class="split-grid">
      <article class="list-card"><h3>主要风险</h3>{render_list(report.get('risks'))}</article>
      <article class="list-card"><h3>数据缺口</h3>{render_list(report.get('data_gaps'))}</article>
    </section>

    <section>
      <div class="section-head"><h2>来源</h2><span class="section-note">仅列直接支持正文的来源</span></div>
      <div class="sources">{render_sources(report)}</div>
    </section>

    <footer>本报告仅作决策辅助，不构成投资建议，不自动下单。市场状态与板块阶段均以所示数据时点为准。</footer>
    """


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON report")
    parser.add_argument("output", type=Path, help="output HTML file")
    parser.add_argument("--template", type=Path, help="override HTML template")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    report = json.loads(args.input.read_text(encoding="utf-8"))
    if not isinstance(report, dict):
        raise ValueError("report root must be a JSON object")
    require_report(report)

    template_path = args.template or Path(__file__).resolve().parents[1] / "assets" / "daily-close-template.html"
    template = template_path.read_text(encoding="utf-8")
    if template.count("{{BODY}}") != 1 or template.count("{{TITLE}}") != 1:
        raise ValueError("template must contain one {{TITLE}} and one {{BODY}} placeholder")

    title = esc(report.get("title") or "A股每日收盘总控")
    output = template.replace("{{TITLE}}", title).replace("{{BODY}}", render_body(report))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(output, encoding="utf-8")
    print(args.output)


if __name__ == "__main__":
    main()
