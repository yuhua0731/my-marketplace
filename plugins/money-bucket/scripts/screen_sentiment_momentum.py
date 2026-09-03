#!/usr/bin/env python3
"""Deterministic three-window A-share sentiment-momentum screen."""

from __future__ import annotations

import argparse
import csv
import math
import re
import sys
from datetime import datetime, time
from pathlib import Path
from typing import Any, Iterable
from zoneinfo import ZoneInfo


TRUTHY = {"1", "true", "yes", "y", "是"}
FALSY = {"0", "false", "no", "n", "否"}
MODES = {"post-auction", "pre-close", "post-close"}
PHASES = {"signal", "auction-confirm"}
ACTIONABLE_STATES = {"conditional_entry", "candidate_next_auction"}
FIRST5_FIELDS = {
    "first5_above_vwap_ratio", "price_vs_vwap_pct",
    "first5_close_vs_prev_close_pct", "first5_low_vs_prev_close_pct",
    "first5_close_vs_open_pct",
}
BOOLEAN_FIELDS = {
    "is_st", "is_suspended", "at_limit", "one_word", "bad_notice",
    "regulatory_risk", "reduction_risk", "rule_excluded",
    "annual_profit_positive", "latest_deducted_profit_positive",
    "prior_day_strong_setup", "above_prior_high", "triple_cross_recent",
    "ma5_above_ma10", "prior_post_close_candidate",
}
PROPORTION_FIELDS = {
    "sector_breadth", "close_location", "upper_shadow_ratio",
    "above_vwap_ratio", "first5_above_vwap_ratio", "auction_sector_breadth",
}
COMMON_REQUIRED = {
    "code", "name", "industry", "price", "liquidity_amount", "listed_days",
    "is_st", "is_suspended", "at_limit", "one_word", "bad_notice",
    "regulatory_risk", "reduction_risk", "rule_excluded",
    "ma5_distance_pct", "three_day_pct", "five_day_pct",
    "consecutive_limit_count", "relative_strength_pp",
    "sector_relative_strength_pp", "sector_breadth", "sector_rank",
}
MODE_REQUIRED = {
    "post-auction": {
        "prior_day_strong_setup", "auction_open_pct",
        "auction_amount_prior_day_pct", "first5_above_vwap_ratio",
        "price_vs_vwap_pct", "first5_close_vs_prev_close_pct",
        "first5_low_vs_prev_close_pct", "first5_close_vs_open_pct",
    },
    "pre-close": {
        "turnover_rate", "pct_change", "projected_volume_ratio_5d",
        "close_location", "upper_shadow_ratio", "above_vwap_ratio",
        "price_vs_vwap_pct", "last30_return_pct", "last30_volume_ratio",
        "above_prior_high", "triple_cross_recent", "days_since_limit_up",
    },
    "post-close": {
        "turnover_rate", "pct_change", "volume_ratio_5d", "close_location",
        "upper_shadow_ratio", "above_prior_high", "triple_cross_recent",
        "days_since_limit_up", "ma5_above_ma10",
    },
}
POST_CLOSE_AUCTION_REQUIRED = {
    "prior_post_close_candidate", "auction_open_pct",
    "auction_amount_prior_day_pct", "auction_sector_relative_strength_pp",
    "auction_sector_breadth",
}
QUALITY_TOTAL = {
    ("post-auction", "signal"): 10,
    ("pre-close", "signal"): 13,
    ("post-close", "signal"): 12,
    ("post-close", "auction-confirm"): 4,
}
QUALITY_NEEDED = {
    ("post-auction", "signal"): 8,
    ("pre-close", "signal"): 10,
    ("post-close", "signal"): 9,
    ("post-close", "auction-confirm"): 4,
}
STATE_ORDER = {
    "conditional_entry": 0,
    "candidate_next_auction": 1,
    "watch_only": 2,
    "pending_open": 3,
    "opening_failure": 4,
    "out_of_window": 5,
    "no_trade": 6,
    "not_selected": 7,
    "data_incomplete": 8,
    "vetoed": 9,
}
BEIJING = ZoneInfo("Asia/Shanghai")


def value_missing(row: dict[str, Any], key: str) -> bool:
    return row.get(key, "") in (None, "")


def as_float(row: dict[str, Any], key: str) -> float:
    if value_missing(row, key):
        raise ValueError(f"missing {key}")
    value = float(row[key])
    if not math.isfinite(value):
        raise ValueError(f"non-finite {key}")
    return value


def optional_float(row: dict[str, Any], key: str) -> float | None:
    try:
        return None if value_missing(row, key) else as_float(row, key)
    except (TypeError, ValueError):
        return None


def as_bool(row: dict[str, Any], key: str) -> bool:
    if value_missing(row, key):
        raise ValueError(f"missing {key}")
    raw = str(row[key]).strip().lower()
    if raw in TRUTHY:
        return True
    if raw in FALSY:
        return False
    raise ValueError(f"invalid boolean {key}={row[key]!r}")


def optional_bool(row: dict[str, Any], key: str) -> bool | None:
    try:
        return None if value_missing(row, key) else as_bool(row, key)
    except ValueError:
        return None


def valid_mainboard_code(code: str) -> bool:
    code = code.zfill(6)
    return code != "000000" and bool(re.fullmatch(r"\d{6}", code)) and code.startswith(
        ("000", "001", "002", "003", "600", "601", "603", "605")
    )


def required_fields(mode: str, phase: str) -> set[str]:
    if mode == "post-close" and phase == "auction-confirm":
        return COMMON_REQUIRED | POST_CLOSE_AUCTION_REQUIRED
    return COMMON_REQUIRED | MODE_REQUIRED[mode]


def invalid_fields(row: dict[str, Any], required: set[str]) -> list[str]:
    errors: list[str] = []
    for key in ("code", "name", "industry"):
        if key in required and not value_missing(row, key) and not str(row[key]).strip():
            errors.append(f"{key} must not be blank")
    for key in sorted(required & BOOLEAN_FIELDS):
        if not value_missing(row, key):
            try:
                as_bool(row, key)
            except ValueError as exc:
                errors.append(str(exc))
    numeric_fields = required - BOOLEAN_FIELDS - {"code", "name", "industry"}
    for key in sorted(numeric_fields):
        if not value_missing(row, key):
            try:
                as_float(row, key)
            except (TypeError, ValueError) as exc:
                errors.append(str(exc))

    price = optional_float(row, "price")
    liquidity = optional_float(row, "liquidity_amount")
    listed = optional_float(row, "listed_days")
    rank = optional_float(row, "sector_rank")
    limits = optional_float(row, "consecutive_limit_count")
    days = optional_float(row, "days_since_limit_up")
    if price is not None and price <= 0:
        errors.append("price must be positive")
    if liquidity is not None and liquidity < 0:
        errors.append("liquidity_amount must be non-negative")
    if listed is not None and listed < 0:
        errors.append("listed_days must be non-negative")
    if listed is not None and not listed.is_integer():
        errors.append("listed_days must be an integer")
    if rank is not None and (rank < 1 or not rank.is_integer()):
        errors.append("sector_rank must be a positive integer")
    if limits is not None and (limits < 0 or not limits.is_integer()):
        errors.append("consecutive_limit_count must be a non-negative integer")
    if days is not None and (days < 0 or not days.is_integer()):
        errors.append("days_since_limit_up must be a non-negative integer; use 999 for none")
    for key in (
        "turnover_rate", "projected_volume_ratio_5d", "volume_ratio_5d",
        "auction_amount_prior_day_pct", "last30_volume_ratio",
    ):
        value = optional_float(row, key)
        if value is not None and value < 0:
            errors.append(f"{key} must be non-negative")
    for key in sorted(required & PROPORTION_FIELDS):
        value = optional_float(row, key)
        if value is not None and not 0 <= value <= 1:
            errors.append(f"{key} must be between 0 and 1")
    return errors


def known_vetoes(
    row: dict[str, Any], mode: str, phase: str, max_price: float
) -> list[str]:
    code = str(row.get("code", "")).strip().zfill(6)
    vetoes: list[str] = []
    if not value_missing(row, "code") and not valid_mainboard_code(code):
        vetoes.append("代码无效或非沪深主板")
    for key, reason in (
        ("is_st", "ST或退市风险"),
        ("is_suspended", "停牌"),
        ("one_word", "一字板不可正常成交"),
        ("bad_notice", "重大不利公告"),
        ("regulatory_risk", "重点监控或停牌核查风险"),
        ("reduction_risk", "重大减持窗口"),
        ("rule_excluded", "最新交易规则排除"),
    ):
        if optional_bool(row, key) is True:
            vetoes.append(reason)
    if (
        (mode != "post-close" or phase == "auction-confirm")
        and optional_bool(row, "at_limit") is True
    ):
        vetoes.append("执行时已涨停")

    listed = optional_float(row, "listed_days")
    price = optional_float(row, "price")
    ma5_gap = optional_float(row, "ma5_distance_pct")
    three_day = optional_float(row, "three_day_pct")
    five_day = optional_float(row, "five_day_pct")
    limit_count = optional_float(row, "consecutive_limit_count")
    if listed is not None and listed < 60:
        vetoes.append("上市不足60个交易日")
    if price is not None and price > max_price:
        vetoes.append("股价超过上限")
    if ma5_gap is not None and not -3 <= ma5_gap <= 10:
        vetoes.append("MA5乖离超限")
    if three_day is not None and three_day > 20:
        vetoes.append("近3日过热")
    if five_day is not None and five_day > 35:
        vetoes.append("近5日过热")
    if limit_count is not None and limit_count >= 3:
        vetoes.append("三连板及以上不追")
    return vetoes


def fundamental_gate(row: dict[str, Any]) -> str:
    annual = optional_bool(row, "annual_profit_positive")
    latest = optional_bool(row, "latest_deducted_profit_positive")
    if annual is None or latest is None:
        return "unknown"
    return "pass" if annual and latest else "fail"


def check(name: str, passed: bool, core: bool = False) -> tuple[str, bool, bool]:
    return name, passed, core


def post_auction_checks(row: dict[str, Any]) -> list[tuple[str, bool, bool]]:
    return [
        check("前日强势结构", as_bool(row, "prior_day_strong_setup"), True),
        check("开盘+1%至+5.5%", 1 <= as_float(row, "auction_open_pct") <= 5.5, True),
        check("竞价量占前日8%–25%", 8 <= as_float(row, "auction_amount_prior_day_pct") <= 25, True),
        check("首5分钟守VWAP", as_float(row, "first5_above_vwap_ratio") >= 0.70 and as_float(row, "price_vs_vwap_pct") >= 0.10, True),
        check("首5分钟守前收", as_float(row, "first5_close_vs_prev_close_pct") > 0 and as_float(row, "first5_low_vs_prev_close_pct") >= -1, True),
        check("首5分钟承接", as_float(row, "first5_close_vs_open_pct") >= -0.5),
        check("个股相对强度", as_float(row, "relative_strength_pp") >= 0.8),
        check("板块未转弱", as_float(row, "sector_relative_strength_pp") >= 0 and as_float(row, "sector_breadth") >= 0.50, True),
        check("板块前三", 1 <= as_float(row, "sector_rank") <= 3, True),
        check("日线距MA5合适", -1 <= as_float(row, "ma5_distance_pct") <= 8),
    ]


def pre_close_checks(row: dict[str, Any]) -> list[tuple[str, bool, bool]]:
    return [
        check("涨幅+2%至+7.5%", 2 <= as_float(row, "pct_change") <= 7.5),
        check("换手4%–22%", 4 <= as_float(row, "turnover_rate") <= 22),
        check("预计量比1.3–3.0", 1.3 <= as_float(row, "projected_volume_ratio_5d") <= 3.0),
        check("截止位置>=0.75", as_float(row, "close_location") >= 0.75, True),
        check("上影<=0.25", as_float(row, "upper_shadow_ratio") <= 0.25),
        check("个股相对强度>=1", as_float(row, "relative_strength_pp") >= 1, True),
        check("13:30后守VWAP", as_float(row, "above_vwap_ratio") >= 0.75 and as_float(row, "price_vs_vwap_pct") >= 0.3, True),
        check("最近30分钟量价健康", as_float(row, "last30_return_pct") > 0 and 1.0 <= as_float(row, "last30_volume_ratio") <= 2.8),
        check("板块共振", as_float(row, "sector_relative_strength_pp") >= 0.5 and as_float(row, "sector_breadth") >= 0.55, True),
        check("板块前三", 1 <= as_float(row, "sector_rank") <= 3, True),
        check("距MA5为-1%至+7%", -1 <= as_float(row, "ma5_distance_pct") <= 7),
        check("突破或三金叉", as_bool(row, "above_prior_high") or as_bool(row, "triple_cross_recent"), True),
        check("近10日涨停记忆", 0 <= as_float(row, "days_since_limit_up") <= 10),
    ]


def post_close_checks(row: dict[str, Any]) -> list[tuple[str, bool, bool]]:
    return [
        check("涨幅>=2.5%", 2.5 <= as_float(row, "pct_change") <= 10.5),
        check("换手5%–25%", 5 <= as_float(row, "turnover_rate") <= 25),
        check("量比1.5–3.5", 1.5 <= as_float(row, "volume_ratio_5d") <= 3.5),
        check("收盘位置>=0.70", as_float(row, "close_location") >= 0.70, True),
        check("上影<=0.30", as_float(row, "upper_shadow_ratio") <= 0.30),
        check("个股相对强度>=1", as_float(row, "relative_strength_pp") >= 1, True),
        check("板块共振", as_float(row, "sector_relative_strength_pp") >= 0.3 and as_float(row, "sector_breadth") >= 0.55, True),
        check("板块前三", 1 <= as_float(row, "sector_rank") <= 3, True),
        check("距MA5为-1%至+8%", -1 <= as_float(row, "ma5_distance_pct") <= 8),
        check("短均线多头", as_bool(row, "ma5_above_ma10")),
        check("突破或三金叉", as_bool(row, "above_prior_high") or as_bool(row, "triple_cross_recent"), True),
        check("涨停记忆", 0 <= as_float(row, "days_since_limit_up") <= 10 or as_bool(row, "at_limit"), True),
    ]


def post_close_auction_checks(row: dict[str, Any]) -> list[tuple[str, bool, bool]]:
    return [
        check("前一日为盘后候选", as_bool(row, "prior_post_close_candidate"), True),
        check("竞价高开+1%至+5.5%", 1 <= as_float(row, "auction_open_pct") <= 5.5, True),
        check("竞价量占前日8%–25%", 8 <= as_float(row, "auction_amount_prior_day_pct") <= 25, True),
        check("板块竞价未转弱", as_float(row, "auction_sector_relative_strength_pp") >= 0 and as_float(row, "auction_sector_breadth") >= 0.50, True),
    ]


def parse_iso(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"invalid ISO datetime: {value}") from exc
    if parsed.tzinfo is None:
        raise argparse.ArgumentTypeError("datetime must include a UTC offset")
    return parsed.astimezone(BEIJING)


def parse_cli_bool(value: str) -> bool:
    raw = value.strip().lower()
    if raw in TRUTHY:
        return True
    if raw in FALSY:
        return False
    raise argparse.ArgumentTypeError("expected true/false")


def validate_run_context(
    as_of: datetime, data_as_of: datetime, mode: str, phase: str,
    trading_day: bool,
) -> None:
    if data_as_of > as_of:
        raise ValueError("--data-as-of cannot be later than --as-of")
    if not trading_day:
        return
    if as_of.weekday() >= 5:
        raise ValueError("--trading-day=true conflicts with a weekend date")
    if data_as_of.date() != as_of.date():
        raise ValueError("intraday snapshot must use data from the same trading day")

    data_time = data_as_of.timetz().replace(tzinfo=None)
    lag_seconds = (as_of - data_as_of).total_seconds()
    if mode == "post-close" and phase == "signal":
        if data_time < time(15, 0):
            raise ValueError("post-close mode requires a completed 15:00 snapshot")
    elif mode == "post-close" and phase == "auction-confirm":
        if data_time < time(9, 25):
            raise ValueError("auction confirmation requires the completed 09:25 auction")
        if lag_seconds > 120:
            raise ValueError("intraday data is more than 2 minutes stale")
    elif mode == "post-auction" and as_of.timetz().replace(tzinfo=None) < time(9, 35):
        if data_time < time(9, 25):
            raise ValueError("pending-open data must include the completed 09:25 auction")
    elif mode == "post-auction":
        if data_time < time(9, 35):
            raise ValueError("post-auction mode requires the completed first 5-minute bar")
        if lag_seconds > 120:
            raise ValueError("intraday data is more than 2 minutes stale")
    elif lag_seconds > 120:
        raise ValueError("intraday data is more than 2 minutes stale")


def validate_evidence_metadata(source: str, adjustment: str, benchmark: str) -> None:
    for label, value in (
        ("source", source), ("adjustment", adjustment), ("benchmark", benchmark),
    ):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"--{label} must not be blank")


def in_execution_window(as_of: datetime, mode: str, phase: str) -> bool:
    current = as_of.timetz().replace(tzinfo=None)
    if mode == "post-auction":
        return time(9, 35) <= current <= time(9, 45)
    if mode == "pre-close":
        return time(13, 55) <= current <= time(14, 20)
    if phase == "auction-confirm":
        return time(9, 25) <= current <= time(9, 30)
    return time(15, 10) <= current <= time(23, 59, 59)


def execution_plan(mode: str, phase: str) -> tuple[str, str, str, str]:
    if mode == "post-auction":
        return ("前日强势＋开盘承接", "09:35–09:45", "成交前跌回前收或VWAP、板块转弱即不交易", "买入当日不可卖；次日若开盘5分钟仍在前收和VWAP下方，按开盘失败处理")
    if mode == "pre-close":
        return ("板块前三＋14点强承接", "13:55–14:20", "成交前跌回VWAP或突破位、板块转弱即不交易", "买入当日不可卖；次日未高开或开盘5分钟跌回前收/VWAP下方，按开盘失败处理")
    if phase == "auction-confirm":
        return ("盘后候选＋次日竞价确认", "次日09:25–09:30", "高开或竞价量超限、板块转弱、新增利空即不交易", "竞价买入当日不可卖；若当日未封板且明显转弱，只能制定下一交易日退出预案")
    return ("涨停记忆＋突破/三金叉", "次日09:25复核", "未通过次日竞价确认即不交易", "候选阶段不持仓；若次日竞价买入，当日仍受T+1限制")


def evaluate_row(
    row: dict[str, Any], mode: str, phase: str, max_price: float, as_of: datetime,
    data_as_of: datetime, source: str, adjustment: str, benchmark: str,
) -> dict[str, Any]:
    result = dict(row)
    result["code"] = str(row.get("code", "")).strip().zfill(6)
    required = required_fields(mode, phase)
    missing = sorted(key for key in required if value_missing(row, key))
    invalid = invalid_fields(row, required)
    vetoes = known_vetoes(row, mode, phase, max_price)
    fund_gate = fundamental_gate(row)
    checks: list[tuple[str, bool, bool]] = []
    filter_reasons: list[str] = []
    key = (mode, phase)

    has_complete_data = not missing and not invalid
    if has_complete_data:
        if mode == "post-close" and phase == "auction-confirm":
            checks = post_close_auction_checks(row)
        elif mode == "post-auction":
            checks = post_auction_checks(row)
        elif mode == "pre-close":
            checks = pre_close_checks(row)
        else:
            checks = post_close_checks(row)
        if as_float(row, "liquidity_amount") < 200_000_000:
            filter_reasons.append("流动性基准成交额不足2亿元")

    passed = [name for name, ok, _ in checks if ok]
    failed = [name for name, ok, _ in checks if not ok]
    core_failed = [name for name, ok, core in checks if core and not ok]
    score = len(passed)
    technical_hit = has_complete_data and not core_failed and score >= QUALITY_NEEDED[key]
    current_time = as_of.timetz().replace(tzinfo=None)
    pending_open = (
        mode == "post-auction" and missing and set(missing).issubset(FIRST5_FIELDS)
        and time(9, 25) <= current_time < time(9, 35) and not invalid
    )
    opening_failure = (
        mode == "post-auction" and has_complete_data
        and (as_float(row, "first5_close_vs_prev_close_pct") <= 0 or as_float(row, "price_vs_vwap_pct") < 0)
    )

    if vetoes:
        state = "vetoed"
    elif pending_open:
        state = "pending_open"
    elif not has_complete_data:
        state = "data_incomplete"
    elif opening_failure:
        state = "opening_failure"
    elif not in_execution_window(as_of, mode, phase):
        state = "out_of_window"
    elif filter_reasons:
        state = "no_trade"
    elif not technical_hit:
        state = "no_trade"
    elif fund_gate != "pass":
        state = "watch_only"
    elif mode == "post-close" and phase == "signal":
        state = "candidate_next_auction"
    else:
        state = "conditional_entry"

    trigger_route, execution_window, invalidation, t1_plan = execution_plan(mode, phase)
    target = "当日封板" if mode == "post-close" and phase == "auction-confirm" else {
        "post-auction": "当日高走或封板",
        "pre-close": "次日高开",
        "post-close": "次日竞价确认后封板",
    }[mode]
    result.update({
        "as_of": as_of.isoformat(), "data_as_of": data_as_of.isoformat(),
        "source": source, "adjustment": adjustment, "benchmark": benchmark,
        "screen_mode": mode, "screen_phase": phase, "signal_state": state,
        "selection_role": "", "selection_exclusion": "",
        "quality_score": score, "quality_total": QUALITY_TOTAL[key],
        "passed_items": "|".join(passed), "failed_items": "|".join(failed),
        "core_failures": "|".join(core_failed),
        "filter_reasons": "|".join(filter_reasons),
        "veto_reasons": "|".join(vetoes),
        "missing_fields": "|".join(missing), "invalid_fields": "|".join(invalid),
        "fundamental_gate": fund_gate, "trigger_route": trigger_route,
        "target_scenario": target, "execution_window": execution_window,
        "pre_trade_invalidation": invalidation, "position_limit": "默认100股，服从最新交易规则",
        "t1_plan": t1_plan,
    })
    return result


def sort_number(row: dict[str, Any], key: str, default: float = -999.0) -> float:
    value = optional_float(row, key)
    return default if value is None else value


def result_key(row: dict[str, Any]) -> tuple[Any, ...]:
    return (
        STATE_ORDER.get(str(row["signal_state"]), 99),
        -int(row["quality_score"]), -sort_number(row, "relative_strength_pp"),
        str(row.get("code", "")),
    )


def apply_selection_policy(rows: list[dict[str, Any]], max_candidates: int) -> None:
    selected_codes: set[str] = set()
    selected_industries: set[str] = set()
    selected_count = 0
    for row in sorted(rows, key=result_key):
        if row["signal_state"] not in ACTIONABLE_STATES:
            continue
        code = str(row["code"])
        industry = str(row.get("industry", "")).strip()
        reason = ""
        if code in selected_codes:
            reason = "重复代码"
        elif industry in selected_industries:
            reason = "同一行业仅保留更强一只"
        elif selected_count >= max_candidates:
            reason = "超过候选数量上限"
        if reason:
            row["signal_state"] = "not_selected"
            row["selection_exclusion"] = reason
            continue
        selected_codes.add(code)
        selected_industries.add(industry)
        row["selection_role"] = "primary" if selected_count == 0 else "reserve"
        selected_count += 1


def evaluate(
    rows: Iterable[dict[str, Any]], mode: str, phase: str, max_price: float,
    max_candidates: int, as_of: datetime, data_as_of: datetime,
    source: str, adjustment: str, benchmark: str, trading_day: bool = True,
) -> list[dict[str, Any]]:
    validate_evidence_metadata(source, adjustment, benchmark)
    validate_run_context(as_of, data_as_of, mode, phase, trading_day)
    if not trading_day:
        return []
    results = [
        evaluate_row(row, mode, phase, max_price, as_of, data_as_of, source, adjustment, benchmark)
        for row in rows
    ]
    apply_selection_policy(results, max_candidates)
    return sorted(results, key=result_key)


def read_csv(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(rows: list[dict[str, Any]], output: Path | None) -> None:
    if not rows:
        return
    fields: list[str] = []
    for row in rows:
        for key in row:
            if key not in fields:
                fields.append(key)
    stream = output.open("w", encoding="utf-8", newline="") if output else sys.stdout
    try:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    finally:
        if output:
            stream.close()


def base_fixture(code: str = "600001", industry: str = "样本行业") -> dict[str, Any]:
    return {
        "code": code, "name": "样本", "industry": industry, "price": 12,
        "liquidity_amount": 600_000_000, "listed_days": 800,
        "is_st": False, "is_suspended": False, "at_limit": False,
        "one_word": False, "bad_notice": False, "regulatory_risk": False,
        "reduction_risk": False, "rule_excluded": False,
        "annual_profit_positive": True, "latest_deducted_profit_positive": True,
        "ma5_distance_pct": 4, "three_day_pct": 11, "five_day_pct": 18,
        "consecutive_limit_count": 1, "relative_strength_pp": 2,
        "sector_relative_strength_pp": 1, "sector_breadth": 0.67,
        "sector_rank": 1,
    }


def post_fixture(code: str = "600001", industry: str = "样本行业") -> dict[str, Any]:
    return base_fixture(code, industry) | {
        "turnover_rate": 12, "pct_change": 7, "volume_ratio_5d": 2.2,
        "close_location": 0.86, "upper_shadow_ratio": 0.12,
        "above_prior_high": True, "triple_cross_recent": False,
        "days_since_limit_up": 2, "ma5_above_ma10": True,
    }


def self_test() -> None:
    post_time = parse_iso("2026-09-03T15:20:00+08:00")
    open_time = parse_iso("2026-09-03T09:36:00+08:00")
    pre_time = parse_iso("2026-09-03T14:00:00+08:00")
    data_time = parse_iso("2026-09-03T14:00:00+08:00")
    meta = (data_time, "fixture", "forward", "fixture-index")

    post = post_fixture()
    assert evaluate_row(post, "post-close", "signal", 50, post_time, *meta)["signal_state"] == "candidate_next_auction"
    assert evaluate_row(post | {"latest_deducted_profit_positive": False}, "post-close", "signal", 50, post_time, *meta)["signal_state"] == "watch_only"

    pre = base_fixture() | {
        "turnover_rate": 12, "pct_change": 5, "projected_volume_ratio_5d": 2.0,
        "close_location": 0.88, "upper_shadow_ratio": 0.10,
        "above_vwap_ratio": 0.90, "price_vs_vwap_pct": 0.8,
        "last30_return_pct": 0.9, "last30_volume_ratio": 1.6,
        "above_prior_high": True, "triple_cross_recent": False,
        "days_since_limit_up": 3,
    }
    assert evaluate_row(pre, "pre-close", "signal", 50, pre_time, *meta)["signal_state"] == "conditional_entry"
    assert evaluate_row(pre, "pre-close", "signal", 50, parse_iso("2026-09-03T14:21:00+08:00"), *meta)["signal_state"] == "out_of_window"

    auction = base_fixture() | {
        "prior_day_strong_setup": True, "auction_open_pct": 3.8,
        "auction_amount_prior_day_pct": 12, "first5_above_vwap_ratio": 0.85,
        "price_vs_vwap_pct": 0.4, "first5_close_vs_prev_close_pct": 4.1,
        "first5_low_vs_prev_close_pct": 2.7, "first5_close_vs_open_pct": 0.3,
    }
    assert evaluate_row(auction, "post-auction", "signal", 50, open_time, *meta)["signal_state"] == "conditional_entry"
    assert evaluate_row(auction | {"auction_open_pct": 5.6}, "post-auction", "signal", 50, open_time, *meta)["signal_state"] == "no_trade"

    pending = auction.copy()
    for field in FIRST5_FIELDS:
        pending[field] = ""
    assert evaluate_row(pending, "post-auction", "signal", 50, parse_iso("2026-09-03T09:30:00+08:00"), *meta)["signal_state"] == "pending_open"
    assert evaluate_row(pending, "post-auction", "signal", 50, open_time, *meta)["signal_state"] == "data_incomplete"
    assert evaluate_row(pending | {"regulatory_risk": True}, "post-auction", "signal", 50, open_time, *meta)["signal_state"] == "vetoed"
    incomplete_fund = evaluate_row(
        pending | {"latest_deducted_profit_positive": False},
        "post-auction", "signal", 50, open_time, *meta,
    )
    assert incomplete_fund["signal_state"] == "data_incomplete"
    assert incomplete_fund["fundamental_gate"] == "fail"

    failed_open = auction | {
        "first5_close_vs_prev_close_pct": -0.1, "price_vs_vwap_pct": -0.1,
    }
    assert evaluate_row(failed_open, "post-auction", "signal", 50, open_time, *meta)["signal_state"] == "opening_failure"

    assert evaluate_row(post_fixture("003000"), "post-close", "signal", 50, post_time, *meta)["signal_state"] == "candidate_next_auction"
    assert evaluate_row(post | {"code": "600ABC"}, "post-close", "signal", 50, post_time, *meta)["signal_state"] == "vetoed"
    assert evaluate_row(post | {"relative_strength_pp": "NaN"}, "post-close", "signal", 50, post_time, *meta)["signal_state"] == "data_incomplete"
    assert evaluate_row(post | {"days_since_limit_up": -1}, "post-close", "signal", 50, post_time, *meta)["signal_state"] == "data_incomplete"
    assert evaluate_row(post | {"sector_rank": 0}, "post-close", "signal", 50, post_time, *meta)["signal_state"] == "data_incomplete"
    assert evaluate_row(post | {"relative_strength_pp": "bad"}, "post-close", "signal", 50, post_time, *meta)["quality_total"] == 12

    confirm = base_fixture() | {
        "prior_post_close_candidate": True, "auction_open_pct": 4,
        "auction_amount_prior_day_pct": 12,
        "auction_sector_relative_strength_pp": 0.5, "auction_sector_breadth": 0.6,
    }
    confirm_time = parse_iso("2026-09-04T09:26:00+08:00")
    assert evaluate_row(confirm, "post-close", "auction-confirm", 50, confirm_time, *meta)["signal_state"] == "conditional_entry"

    rows = [post_fixture("600001", "行业A"), post_fixture("600002", "行业A"), post_fixture("600003", "行业B"), post_fixture("600004", "行业C"), post_fixture("600005", "行业D")]
    post_data_time = parse_iso("2026-09-03T15:00:00+08:00")
    ranked = evaluate(rows, "post-close", "signal", 50, 3, post_time, post_data_time, "fixture", "forward", "fixture-index")
    selected = [row for row in ranked if row["selection_role"]]
    assert len(selected) == 3 and len({row["industry"] for row in selected}) == 3
    assert any(row["signal_state"] == "not_selected" for row in ranked)

    mixed = evaluate(
        [post_fixture("600010"), post_fixture("600011") | {"relative_strength_pp": "bad"}],
        "post-close", "signal", 50, 3, post_time, post_data_time,
        "fixture", "forward", "fixture-index",
    )
    assert len(mixed) == 2 and any(row["signal_state"] == "data_incomplete" for row in mixed)

    for context in (
        (post_time, parse_iso("2026-09-02T15:00:00+08:00"), "post-close", "signal", True),
        (parse_iso("2026-09-06T15:20:00+08:00"), parse_iso("2026-09-06T15:00:00+08:00"), "post-close", "signal", True),
        (confirm_time, parse_iso("2026-09-03T15:00:00+08:00"), "post-close", "auction-confirm", True),
        (confirm_time, parse_iso("2026-09-04T09:24:00+08:00"), "post-close", "auction-confirm", True),
        (open_time, parse_iso("2026-09-03T09:34:00+08:00"), "post-auction", "signal", True),
    ):
        try:
            validate_run_context(*context)
        except ValueError:
            pass
        else:
            raise AssertionError("stale or non-trading context was accepted")
    print("self-test passed")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path, help="UTF-8 candidate CSV")
    parser.add_argument("--mode", choices=sorted(MODES))
    parser.add_argument("--phase", choices=sorted(PHASES), default="signal")
    parser.add_argument("--as-of", type=parse_iso)
    parser.add_argument("--data-as-of", type=parse_iso)
    parser.add_argument("--source")
    parser.add_argument("--adjustment", choices=("forward", "backward", "none"))
    parser.add_argument("--benchmark")
    parser.add_argument("--trading-day", type=parse_cli_bool)
    parser.add_argument("--calendar-source")
    parser.add_argument("--max-price", type=float, default=50.0)
    parser.add_argument("--max-candidates", type=int, default=3)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.self_test:
        self_test()
        return
    if args.trading_day is False:
        if args.as_of is None or not args.calendar_source or not args.calendar_source.strip():
            raise SystemExit("closed-day checks require --as-of and --calendar-source")
        return
    required_args = (
        args.input, args.mode, args.as_of, args.data_as_of, args.source,
        args.adjustment, args.benchmark, args.trading_day, args.calendar_source,
    )
    if any(value is None for value in required_args):
        raise SystemExit("input, --mode, --as-of, --data-as-of, --source, --adjustment, --benchmark, --trading-day and --calendar-source are required")
    if not args.calendar_source.strip():
        raise SystemExit("--calendar-source must not be blank")
    if args.phase == "auction-confirm" and args.mode != "post-close":
        raise SystemExit("--phase auction-confirm is only valid with --mode post-close")
    if not math.isfinite(args.max_price) or not 0 < args.max_price <= 50:
        raise SystemExit("--max-price must be finite, positive and no greater than 50")
    if not 1 <= args.max_candidates <= 3:
        raise SystemExit("--max-candidates must be between 1 and 3")
    try:
        validate_evidence_metadata(args.source, args.adjustment, args.benchmark)
        validate_run_context(
            args.as_of, args.data_as_of, args.mode, args.phase, args.trading_day
        )
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    rows = evaluate(
        read_csv(args.input), args.mode, args.phase, args.max_price,
        args.max_candidates, args.as_of, args.data_as_of,
        args.source, args.adjustment, args.benchmark, args.trading_day,
    )
    for row in rows:
        row["trading_day"] = True
        row["calendar_source"] = args.calendar_source
    write_csv(rows, args.output)


if __name__ == "__main__":
    main()
