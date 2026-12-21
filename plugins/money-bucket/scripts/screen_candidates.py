#!/usr/bin/env python3
"""Apply the two-stage A-share tail-session screen to a UTF-8 CSV."""

from __future__ import annotations

import argparse
import csv
import math
import sys
from pathlib import Path
from typing import Any, Iterable


TRUTHY = {"1", "true", "yes", "y", "是"}
STOCK_BUY_COMMISSION_RATE = 0.00009
CORE_ITEMS = {"相对强度", "尾盘量价"}
DEEP_FIELDS = {
    "relative_strength_pp",
    "tail_above_vwap_ratio",
    "close_vwap_pct",
    "close_location",
    "upper_shadow_ratio",
    "tail_volume_ratio",
    "tail_return_pct",
    "sector_breadth",
    "sector_relative_strength_pp",
    "ma5_distance_pct",
    "auction_jump_pct",
    "bad_notice",
}
BOTTOM_OPTIONAL_FIELDS = {
    "volume_ratio_5d",
    "projected_volume_ratio_5d",
    "volume_1430_share_median_20d",
    "projected_volume",
    "projected_turnover_rate",
    "bottom_signal_turnover_rate",
    "drawdown_from_20d_high_pct",
    "bottom_signal_age_days",
    "bottom_signal_low",
    "bottom_signal_high",
    "post_signal_low",
    "post_signal_volume_ratio",
}
BOTTOM_PRECOMPUTED_STATES = {
    "signal", "pending", "confirmed", "invalid", "expired", "rejected",
}
BREAKOUT_STATES = {
    "fresh_breakout", "weak_breakout", "near_resistance",
    "healthy_pullback", "other",
}
BOTTOM_MERGE_FIELDS = BOTTOM_OPTIONAL_FIELDS | {
    "bottom_volume_state",
    "bottom_volume_reasons",
    "bottom_signal_date",
    "bottom_confirm_date",
    "bottom_confirmation_age_days",
    "bottom_signal_pct_change",
    "bottom_signal_turnover_rate",
    "bottom_signal_close_location",
    "bottom_signal_upper_shadow_ratio",
}


def as_float(row: dict[str, Any], key: str) -> float:
    value = row.get(key, "")
    if value in (None, ""):
        raise ValueError(f"missing {key}")
    return float(value)


def as_bool(row: dict[str, Any], key: str) -> bool:
    return str(row.get(key, "")).strip().lower() in TRUTHY


def optional_float(row: dict[str, Any], key: str) -> float | None:
    value = row.get(key, "")
    if value in (None, ""):
        return None
    return float(value)


def ma_alignment_tag(row: dict[str, Any]) -> str:
    values = {
        key: optional_float(row, key)
        for key in ("ma5", "ma10", "ma5_prev", "ma10_prev")
    }
    if any(value is None for value in values.values()):
        return ""
    if (
        values["ma5"] > values["ma10"]
        and values["ma5"] > values["ma5_prev"]
        and values["ma10"] > values["ma10_prev"]
    ):
        return "bullish_alignment"
    return "mixed"


def breakout_state(row: dict[str, Any], ma_tag: str) -> tuple[str, float | None]:
    """Classify trend location without changing the six-factor score."""
    precomputed = str(row.get("breakout_state", "")).strip()
    prior_high = optional_float(row, "prior_20d_high")
    if precomputed in BREAKOUT_STATES:
        gap = None if prior_high is None else (as_float(row, "price") / prior_high - 1) * 100
        return precomputed, gap
    if prior_high is None or prior_high <= 0:
        return "", None
    gap = (as_float(row, "price") / prior_high - 1) * 100
    volume_ratio = optional_float(row, "signal_volume_ratio_20d")
    if gap > 0:
        return ("fresh_breakout" if volume_ratio is not None and volume_ratio >= 1.2
                else "weak_breakout"), gap
    if gap >= -2:
        return "near_resistance", gap
    if (
        gap >= -8
        and ma_tag == "bullish_alignment"
        and -1 <= as_float(row, "ma5_distance_pct") <= 5
    ):
        return "healthy_pullback", gap
    return "other", gap


def candidate_tier(status: str, breakout: str) -> str:
    if status == "watch" and breakout in {"fresh_breakout", "healthy_pullback"}:
        return "A"
    if status in {"watch", "reserve"} and breakout:
        return "B"
    return ""


def prefilter(
    row: dict[str, Any], min_amount: float, max_lot_cost: float
) -> list[str]:
    reasons: list[str] = []
    if as_bool(row, "is_st"):
        reasons.append("ST或退市风险")
    if as_bool(row, "is_suspended"):
        reasons.append("停牌")
    if as_bool(row, "at_limit"):
        reasons.append("涨跌停或流动性受限")
    if as_float(row, "listed_days") < 60:
        reasons.append("上市不足60个交易日")
    if as_float(row, "amount") < min_amount:
        reasons.append("成交额不足")
    turnover = as_float(row, "turnover_rate")
    if not 1 <= turnover <= 12:
        reasons.append("换手率不在1%–12%")
    day_move = as_float(row, "pct_change")
    if not -1 <= day_move <= 5.5:
        reasons.append("当日涨跌幅不在-1%–5.5%")
    if as_float(row, "three_day_pct") > 15:
        reasons.append("近3日涨幅过高")
    if as_float(row, "five_day_pct") > 25:
        reasons.append("近5日涨幅过高")
    lot_amount = as_float(row, "price") * 100
    lot_cost = lot_amount * (1 + STOCK_BUY_COMMISSION_RATE)
    if max_lot_cost > 0 and lot_cost > max_lot_cost:
        reasons.append("一手成本超过单只试仓上限")
    return reasons


def score_row(row: dict[str, Any]) -> tuple[int, list[str], list[str]]:
    points: list[str] = []
    vetoes: list[str] = []

    if as_float(row, "relative_strength_pp") >= 0.8:
        points.append("相对强度")
    if (
        as_float(row, "tail_above_vwap_ratio") >= 0.70
        and as_float(row, "close_vwap_pct") >= 0.20
    ):
        points.append("均价线")
    if (
        as_float(row, "close_location") >= 0.75
        and as_float(row, "upper_shadow_ratio") <= 0.30
    ):
        points.append("收盘位置")
    tail_volume = as_float(row, "tail_volume_ratio")
    healthy_tail = (
        1.1 <= tail_volume <= 2.2
        and as_float(row, "tail_return_pct") > 0
    )
    strong_tail = (
        2.2 < tail_volume <= 2.8
        and as_float(row, "tail_return_pct") >= 0.3
        and as_float(row, "close_location") >= 0.85
        and as_float(row, "upper_shadow_ratio") <= 0.15
        and as_float(row, "close_vwap_pct") >= 0.5
        and as_float(row, "tail_above_vwap_ratio") >= 0.70
    )
    if healthy_tail or strong_tail:
        points.append("尾盘量价")
    if (
        as_float(row, "sector_breadth") >= 0.55
        and as_float(row, "sector_relative_strength_pp") >= 0
    ):
        points.append("板块共振")
    if (
        -1 <= as_float(row, "ma5_distance_pct") <= 5
        and as_float(row, "three_day_pct") <= 12
        and as_float(row, "five_day_pct") <= 18
    ):
        points.append("日线位置")

    if as_float(row, "auction_jump_pct") > 1.2:
        vetoes.append("收盘竞价突拉")
    if as_bool(row, "bad_notice"):
        vetoes.append("重大不利公告或事件")
    if tail_volume > 2.8 and as_float(row, "upper_shadow_ratio") > 0.35:
        vetoes.append("爆量长上影")
    return len(points), points, vetoes


def bottom_volume_state(row: dict[str, Any]) -> tuple[str, list[str]]:
    """Classify an optional bottom-volume pattern without changing six-factor score."""
    precomputed = str(row.get("bottom_volume_state", "")).strip()
    if precomputed in BOTTOM_PRECOMPUTED_STATES:
        reasons = [
            reason for reason in str(row.get("bottom_volume_reasons", "")).split("|")
            if reason
        ]
        return precomputed, reasons

    provided = any(row.get(key, "") not in (None, "") for key in BOTTOM_OPTIONAL_FIELDS)
    if not provided:
        return "", []

    age = optional_float(row, "bottom_signal_age_days")
    if age is None:
        age = 0

    if age <= 0:
        reasons: list[str] = []
        volume_ratio = optional_float(row, "projected_volume_ratio_5d")
        projected_turnover = optional_float(row, "projected_turnover_rate")
        if projected_turnover is None:
            projected_turnover = optional_float(row, "bottom_signal_turnover_rate")
        drawdown = optional_float(row, "drawdown_from_20d_high_pct")
        if volume_ratio is None or not 2.5 <= volume_ratio <= 3.5:
            reasons.append("14:30预计五日量比不在2.5–3.5")
        if projected_turnover is None or not 1 <= projected_turnover <= 12:
            reasons.append("14:30预计换手率不在1%–12%")
        if drawdown is None or drawdown > -15:
            reasons.append("距20日高点回撤不足15%")
        price = as_float(row, "price")
        opening = as_float(row, "open")
        if not (math.isfinite(price) and math.isfinite(opening) and price > 0 and opening > 0):
            raise ValueError(f"D0 价格必须为正且有限，price={price}, open={opening}")
        if price <= opening:
            reasons.append("信号日截止价未高于开盘价")
        if as_float(row, "close_location") < 0.75:
            reasons.append("收盘位置不足0.75")
        if as_float(row, "upper_shadow_ratio") > 0.25:
            reasons.append("上影线超过0.25")
        return ("rejected", reasons) if reasons else ("signal", [])

    required = {
        key: optional_float(row, key)
        for key in (
            "bottom_signal_low",
            "bottom_signal_high",
            "post_signal_low",
            "post_signal_volume_ratio",
        )
    }
    missing = [key for key, value in required.items() if value is None]
    if missing:
        return "needs_confirmation_data", ["缺少字段:" + ",".join(missing)]

    signal_low = float(required["bottom_signal_low"])
    signal_high = float(required["bottom_signal_high"])
    post_low = float(required["post_signal_low"])
    post_volume_ratio = float(required["post_signal_volume_ratio"])
    if post_low < signal_low:
        return "invalid", ["跌破信号日低点"]
    if age > 3:
        return "expired", ["3个交易日内未确认"]
    if post_volume_ratio <= 0.75 and as_float(row, "price") > signal_high:
        return "confirmed", []
    return "pending", ["等待缩量不破低点并突破信号日高点"]


def merge_bottom_signals(
    rows: Iterable[dict[str, Any]], signals: Iterable[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Join the latest precomputed bottom-volume signal onto each snapshot row."""
    latest: dict[str, dict[str, Any]] = {}
    for signal in signals:
        raw_code = str(signal.get("code", "")).strip()
        if not raw_code:
            continue
        code = raw_code.zfill(6)
        state = str(signal.get("bottom_volume_state", ""))
        signal_age = optional_float(signal, "bottom_signal_age_days")
        confirm_age = optional_float(signal, "bottom_confirmation_age_days")
        active = (
            state in {"signal", "pending"} and (signal_age is None or signal_age <= 3)
        ) or (
            state == "confirmed" and (confirm_age is None or confirm_age <= 3)
        )
        if not active:
            continue
        current = latest.get(code)
        if current is None or str(signal.get("bottom_signal_date", "")) > str(
            current.get("bottom_signal_date", "")
        ):
            latest[code] = signal

    merged: list[dict[str, Any]] = []
    for source in rows:
        row = dict(source)
        raw_code = str(row.get("code", "")).strip()
        signal = latest.get(raw_code.zfill(6)) if raw_code else None
        if signal:
            row.update(
                {key: signal.get(key, "") for key in BOTTOM_MERGE_FIELDS if key in signal}
            )
        merged.append(row)
    return merged


def evaluate(
    rows: Iterable[dict[str, Any]], min_amount: float, max_lot_cost: float
) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for source in rows:
        row = dict(source)
        try:
            ma_tag = ma_alignment_tag(row)
        except (TypeError, ValueError):
            ma_tag = ""
        try:
            breakout, breakout_gap = breakout_state(row, ma_tag)
        except (TypeError, ValueError):
            breakout, breakout_gap = "", None
        try:
            bottom_state, bottom_reasons = bottom_volume_state(row)
        except (TypeError, ValueError) as exc:
            bottom_state = "needs_confirmation_data"
            bottom_reasons = [f"底部放量字段错误: {exc}"]
        try:
            basic_filter_reasons = prefilter(row, min_amount, max_lot_cost)
        except (TypeError, ValueError) as exc:
            basic_filter_reasons = [f"基础字段错误: {exc}"]
        filter_reasons = list(basic_filter_reasons)

        score = 0
        points: list[str] = []
        vetoes: list[str] = []
        missing_core: list[str] = []
        if filter_reasons:
            status = "filtered"
        else:
            missing = sorted(key for key in DEEP_FIELDS if row.get(key, "") == "")
            if missing:
                status = "needs_intraday_data"
                filter_reasons = ["缺少精评字段: " + ",".join(missing)]
            else:
                try:
                    score, points, vetoes = score_row(row)
                except (TypeError, ValueError) as exc:
                    status = "needs_intraday_data"
                    filter_reasons = [f"精评字段错误: {exc}"]
                else:
                    missing_core = sorted(CORE_ITEMS.difference(points))
                    if vetoes:
                        status = "veto"
                    elif score >= 5 and not missing_core:
                        status = "watch"
                    elif score >= 4:
                        status = "reserve"
                    else:
                        status = "reject"

        if bottom_state == "confirmed":
            bottom_pool_status = "blocked" if basic_filter_reasons or vetoes else "review"
        elif bottom_state in {"signal", "pending"}:
            bottom_pool_status = "blocked" if basic_filter_reasons else "observe"
        elif bottom_state:
            bottom_pool_status = "inactive"
        else:
            bottom_pool_status = ""

        row.update(
            {
                "screen_status": status,
                "tail_score": score,
                "score_items": "|".join(points),
                "core_gate": "pass" if points and not missing_core else "fail" if points else "",
                "missing_core_items": "|".join(missing_core),
                "filter_reasons": "|".join(filter_reasons),
                "veto_reasons": "|".join(vetoes),
                "bottom_volume_state": bottom_state,
                "bottom_volume_reasons": "|".join(bottom_reasons),
                "bottom_pool_status": bottom_pool_status,
                "ma_alignment_tag": ma_tag,
                "breakout_state": breakout,
                "breakout_gap_pct": "" if breakout_gap is None else round(breakout_gap, 4),
                "candidate_tier": candidate_tier(status, breakout),
            }
        )
        results.append(row)

    order = {"watch": 0, "reserve": 1, "veto": 2, "reject": 3,
             "needs_intraday_data": 4, "filtered": 5}
    bottom_order = {"confirmed": 0, "signal": 1, "pending": 2}
    tier_order = {"A": 0, "B": 1, "": 2}
    return sorted(
        results,
        key=lambda row: (
            0 if row["screen_status"] == "watch" or row["bottom_pool_status"] == "review"
            else order.get(str(row["screen_status"]), 9) + 1,
            tier_order.get(str(row["candidate_tier"]), 3),
            bottom_order.get(str(row["bottom_volume_state"]), 9),
            -int(row["tail_score"]),
        ),
    )


def write_csv(rows: list[dict[str, Any]], output: Path | None) -> None:
    if not rows:
        return
    fields = list(rows[0])
    stream = output.open("w", encoding="utf-8", newline="") if output else sys.stdout
    try:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    finally:
        if output:
            stream.close()


def self_test() -> None:
    base = {
        "code": "600000", "name": "示例", "price": "20", "pct_change": "3",
        "amount": "300000000", "turnover_rate": "4", "listed_days": "1000",
        "is_st": "false", "is_suspended": "false", "at_limit": "false",
        "three_day_pct": "7", "five_day_pct": "10", "relative_strength_pp": "1.2",
        "tail_above_vwap_ratio": "0.8", "close_vwap_pct": "0.4",
        "close_location": "0.85", "upper_shadow_ratio": "0.15",
        "tail_volume_ratio": "1.5", "tail_return_pct": "0.8",
        "sector_breadth": "0.65", "sector_relative_strength_pp": "0.5",
        "ma5_distance_pct": "2", "auction_jump_pct": "0.2", "bad_notice": "false",
        "ma5": "20.1", "ma10": "19.8", "ma5_prev": "20.0", "ma10_prev": "19.7",
        "prior_20d_high": "19.8", "signal_day_high": "20.2",
        "signal_volume_ratio_20d": "1.3",
    }
    weak = dict(base, code="600001", amount="10000000")
    no_relative = dict(base, code="600002", relative_strength_pp="0.1")
    no_tail = dict(base, code="600003", tail_return_pct="-0.1")
    strong_tail = dict(
        base,
        code="600004",
        tail_volume_ratio="2.63",
        tail_return_pct="0.42",
        close_location="0.875",
        upper_shadow_ratio="0.125",
        close_vwap_pct="0.51",
        tail_above_vwap_ratio="1.0",
    )
    crowded_stall = dict(
        strong_tail,
        code="600005",
        tail_return_pct="0.05",
    )
    blowoff = dict(
        base,
        code="600006",
        tail_volume_ratio="3.1",
        upper_shadow_ratio="0.4",
    )
    bottom_signal = dict(
        base,
        code="600007",
        open="19.80",
        projected_volume_ratio_5d="2.9",
        projected_turnover_rate="4",
        drawdown_from_20d_high_pct="-22",
        bottom_signal_age_days="0",
        close_location="0.82",
        upper_shadow_ratio="0.12",
    )
    # A low open can produce a bullish candle even below the previous close.
    assert bottom_volume_state(dict(bottom_signal, pct_change="-0.5"))[0] == "signal"
    for opening in ("20", "20.10"):
        state, reasons = bottom_volume_state(dict(bottom_signal, open=opening))
        assert state == "rejected" and "信号日截止价未高于开盘价" in reasons
    no_open = dict(bottom_signal)
    del no_open["open"]
    for invalid in (no_open, dict(no_open, open="0"), dict(no_open, open="nan")):
        check = evaluate([invalid], min_amount=100_000_000, max_lot_cost=4000)[0]
        assert check["bottom_volume_state"] == "needs_confirmation_data"
        assert "open" in check["bottom_volume_reasons"]
    assert bottom_volume_state(dict(base, open="19.80")) == ("", [])
    bottom_long_shadow = dict(
        bottom_signal,
        code="600793",
        close_location="0.486",
        upper_shadow_ratio="0.514",
    )
    bottom_confirmed = dict(
        base,
        code="600008",
        price="20.5",
        bottom_signal_age_days="2",
        bottom_signal_low="18",
        bottom_signal_high="20",
        post_signal_low="18.2",
        post_signal_volume_ratio="0.70",
    )
    bottom_invalid = dict(
        bottom_confirmed,
        code="600009",
        post_signal_low="17.9",
    )
    bottom_precomputed = dict(
        base,
        code="600010",
        relative_strength_pp="0.1",
        tail_return_pct="-0.1",
        bottom_volume_state="confirmed",
        bottom_volume_reasons="",
        bottom_signal_date="2026-08-01",
    )
    near_resistance = dict(base, code="600011", prior_20d_high="20.3")
    healthy_pullback = dict(base, code="600012", prior_20d_high="21.5")
    weak_breakout = dict(
        base, code="600013", prior_20d_high="19.8", signal_volume_ratio_20d="1.0"
    )
    fee_boundary_pass = dict(base, code="600014", price="39.99")
    fee_boundary_fail = dict(base, code="600015", price="40.00")
    results = evaluate(
        [
            base, weak, no_relative, no_tail, strong_tail, crowded_stall, blowoff,
            bottom_signal, bottom_long_shadow, bottom_confirmed, bottom_invalid,
            bottom_precomputed,
            near_resistance, healthy_pullback, weak_breakout,
            fee_boundary_pass, fee_boundary_fail,
        ],
        min_amount=100_000_000,
        max_lot_cost=4000,
    )
    by_code = {row["code"]: row for row in results}
    assert by_code["600000"]["screen_status"] == "watch"
    assert by_code["600000"]["tail_score"] == 6
    assert by_code["600000"]["core_gate"] == "pass"
    assert by_code["600000"]["ma_alignment_tag"] == "bullish_alignment"
    assert by_code["600000"]["breakout_state"] == "fresh_breakout"
    assert by_code["600000"]["candidate_tier"] == "A"
    assert by_code["600001"]["screen_status"] == "filtered"
    assert by_code["600002"]["screen_status"] == "reserve"
    assert by_code["600002"]["tail_score"] == 5
    assert by_code["600002"]["missing_core_items"] == "相对强度"
    assert by_code["600003"]["screen_status"] == "reserve"
    assert by_code["600003"]["tail_score"] == 5
    assert by_code["600003"]["missing_core_items"] == "尾盘量价"
    assert by_code["600004"]["screen_status"] == "watch"
    assert by_code["600004"]["tail_score"] == 6
    assert by_code["600004"]["core_gate"] == "pass"
    assert by_code["600005"]["screen_status"] == "reserve"
    assert by_code["600005"]["tail_score"] == 5
    assert by_code["600005"]["missing_core_items"] == "尾盘量价"
    assert by_code["600006"]["screen_status"] == "veto"
    assert by_code["600006"]["veto_reasons"] == "爆量长上影"
    assert by_code["600007"]["bottom_volume_state"] == "signal"
    assert by_code["600793"]["bottom_volume_state"] == "rejected"
    assert "收盘位置不足0.75" in by_code["600793"]["bottom_volume_reasons"]
    assert by_code["600008"]["bottom_volume_state"] == "confirmed"
    assert by_code["600009"]["bottom_volume_state"] == "invalid"
    assert by_code["600010"]["bottom_volume_state"] == "confirmed"
    assert by_code["600010"]["bottom_pool_status"] == "review"
    assert by_code["600010"]["screen_status"] == "reserve"
    assert by_code["600011"]["breakout_state"] == "near_resistance"
    assert by_code["600011"]["candidate_tier"] == "B"
    assert by_code["600012"]["breakout_state"] == "healthy_pullback"
    assert by_code["600012"]["candidate_tier"] == "A"
    assert by_code["600013"]["breakout_state"] == "weak_breakout"
    assert by_code["600013"]["candidate_tier"] == "B"
    assert by_code["600014"]["screen_status"] == "watch"
    assert by_code["600015"]["screen_status"] == "filtered"
    watch_rows = [row for row in results if row["screen_status"] == "watch"]
    assert [row["candidate_tier"] for row in watch_rows[:2]] == ["A", "A"]
    merged = merge_bottom_signals(
        [base],
        [{
            "code": "600000", "bottom_volume_state": "pending",
            "bottom_signal_date": "2026-08-02", "bottom_signal_age_days": "1",
        }],
    )
    assert merged[0]["bottom_volume_state"] == "pending"
    stale = merge_bottom_signals(
        [base],
        [{
            "code": "600000", "bottom_volume_state": "confirmed",
            "bottom_signal_date": "2026-07-20", "bottom_confirmation_age_days": "4",
        }],
    )
    assert "bottom_volume_state" not in stale[0]
    print("self-test passed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path, help="UTF-8 input CSV")
    parser.add_argument("--output", type=Path, help="write ranked CSV here")
    parser.add_argument(
        "--bottom-signals", type=Path,
        help="CSV produced by scan_bottom_volume.py",
    )
    parser.add_argument("--min-amount", type=float, default=100_000_000)
    parser.add_argument("--max-lot-cost", type=float, default=0)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return
    if not args.input:
        parser.error("input CSV is required unless --self-test is used")
    with args.input.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if args.bottom_signals:
        with args.bottom_signals.open(encoding="utf-8-sig", newline="") as stream:
            rows = merge_bottom_signals(rows, csv.DictReader(stream))
    write_csv(evaluate(rows, args.min_amount, args.max_lot_cost), args.output)


if __name__ == "__main__":
    main()
