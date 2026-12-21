#!/usr/bin/env python3
"""Find projected intraday bottom-volume signals and confirmation states."""

from __future__ import annotations

import argparse
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable


REQUIRED_FIELDS = {
    "date", "code", "name", "open", "high", "low", "close", "volume",
    "volume_1430", "turnover_rate_1430",
}
OUTPUT_FIELDS = [
    "as_of_date", "code", "name", "bottom_volume_state",
    "bottom_volume_reasons", "bottom_signal_date", "bottom_confirm_date",
    "bottom_signal_age_days", "bottom_confirmation_age_days",
    "volume_ratio_5d", "projected_volume_ratio_5d",
    "volume_1430_share_median_20d", "projected_volume",
    "drawdown_from_20d_high_pct",
    "bottom_signal_pct_change", "bottom_signal_turnover_rate",
    "bottom_signal_close_location", "bottom_signal_upper_shadow_ratio",
    "bottom_signal_low", "bottom_signal_high", "post_signal_low",
    "post_signal_volume_ratio", "price",
]
STATE_ORDER = {"confirmed": 0, "signal": 1, "pending": 2, "invalid": 3, "expired": 4}


def number(row: dict[str, Any], key: str) -> float:
    value = row.get(key, "")
    if value in (None, ""):
        raise ValueError(f"missing {key}")
    return float(value)


def normalize(rows: Iterable[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for source in rows:
        row = dict(source)
        raw_code = str(row.get("code", "")).strip()
        if not raw_code:
            raise ValueError("missing code")
        code = raw_code.zfill(6)
        row["code"] = code
        for key in (
            "open", "high", "low", "close", "volume", "volume_1430",
            "turnover_rate_1430",
        ):
            row[key] = number(row, key)
        if min(
            row["open"], row["high"], row["low"], row["close"],
            row["volume"], row["volume_1430"],
        ) <= 0:
            raise ValueError(f"{code} contains non-positive OHLCV")
        grouped[code].append(row)
    for series in grouped.values():
        series.sort(key=lambda row: str(row["date"]))
    return grouped


def signal_metrics(
    series: list[dict[str, Any]], index: int
) -> dict[str, float] | None:
    row = series[index]
    reference = series[index - 20:index]
    completion_fractions = [
        item["volume_1430"] / item["volume"]
        for item in reference
        if 0 < item["volume_1430"] <= item["volume"]
    ]
    if len(completion_fractions) < 20:
        return None
    completion_fraction = statistics.median(completion_fractions)
    projected_volume = row["volume_1430"] / completion_fraction
    projected_turnover = row["turnover_rate_1430"] / completion_fraction
    previous_volume = statistics.mean(item["volume"] for item in series[index - 5:index])
    high_20d = max(item["high"] for item in reference)
    day_range = row["high"] - row["low"]
    return {
        "volume_ratio": projected_volume / previous_volume,
        "projected_volume": projected_volume,
        "projected_turnover": projected_turnover,
        "completion_fraction": completion_fraction,
        "drawdown": (row["close"] / high_20d - 1) * 100,
        "pct_change": (row["close"] / series[index - 1]["close"] - 1) * 100,
        "close_location": (row["close"] - row["low"]) / day_range if day_range else 1,
        "upper_shadow": (
            (row["high"] - max(row["open"], row["close"])) / day_range
            if day_range else 0
        ),
    }


def is_signal(row: dict[str, Any], metrics: dict[str, float]) -> bool:
    return (
        2.5 <= metrics["volume_ratio"] <= 3.5
        and metrics["drawdown"] <= -15
        and row["close"] > row["open"]
        and 1 <= metrics["projected_turnover"] <= 12
        and metrics["close_location"] >= 0.75
        and metrics["upper_shadow"] <= 0.25
    )


def classify(
    series: list[dict[str, Any]], signal_index: int
) -> tuple[str, str, str, float, float, int | None]:
    signal = series[signal_index]
    age = len(series) - 1 - signal_index
    post = series[signal_index + 1:min(signal_index + 4, len(series))]
    post_low = min((row["low"] for row in post), default=signal["low"])
    post_volume_ratio = min(
        (row["volume"] / signal["volume"] for row in post), default=1.0
    )
    if age == 0:
        return "signal", "等待1–3日确认", "", post_low, post_volume_ratio, None
    if post_low < signal["low"]:
        return "invalid", "跌破信号日低点", "", post_low, post_volume_ratio, None

    shrink_seen = False
    confirm_index: int | None = None
    for index, row in enumerate(post, start=signal_index + 1):
        if row["volume"] / signal["volume"] <= 0.75:
            shrink_seen = True
        if shrink_seen and row["close"] > signal["high"]:
            confirm_index = index
            break
    if confirm_index is not None:
        return (
            "confirmed", "", str(series[confirm_index]["date"]), post_low,
            post_volume_ratio, len(series) - 1 - confirm_index,
        )
    if age <= 3:
        return (
            "pending", "等待缩量不破低点并突破信号日高点", "", post_low,
            post_volume_ratio, None,
        )
    return (
        "expired", "3个交易日内未确认", "", post_low, post_volume_ratio, None,
    )


def scan(rows: Iterable[dict[str, Any]], lookback: int = 20) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for code, series in normalize(rows).items():
        if len(series) < 21:
            continue
        start = max(20, len(series) - lookback)
        for index in range(start, len(series)):
            metrics = signal_metrics(series, index)
            if metrics is None:
                continue
            signal = series[index]
            if not is_signal(signal, metrics):
                continue
            state, reason, confirm_date, post_low, post_volume_ratio, confirm_age = classify(
                series, index
            )
            results.append(
                {
                    "as_of_date": series[-1]["date"],
                    "code": code,
                    "name": signal["name"],
                    "bottom_volume_state": state,
                    "bottom_volume_reasons": reason,
                    "bottom_signal_date": signal["date"],
                    "bottom_confirm_date": confirm_date,
                    "bottom_signal_age_days": len(series) - 1 - index,
                    "bottom_confirmation_age_days": "" if confirm_age is None else confirm_age,
                    "volume_ratio_5d": round(metrics["volume_ratio"], 4),
                    "projected_volume_ratio_5d": round(metrics["volume_ratio"], 4),
                    "volume_1430_share_median_20d": round(
                        metrics["completion_fraction"], 4
                    ),
                    "projected_volume": round(metrics["projected_volume"], 4),
                    "drawdown_from_20d_high_pct": round(metrics["drawdown"], 4),
                    "bottom_signal_pct_change": round(metrics["pct_change"], 4),
                    "bottom_signal_turnover_rate": round(
                        metrics["projected_turnover"], 4
                    ),
                    "bottom_signal_close_location": round(metrics["close_location"], 4),
                    "bottom_signal_upper_shadow_ratio": round(metrics["upper_shadow"], 4),
                    "bottom_signal_low": signal["low"],
                    "bottom_signal_high": signal["high"],
                    "post_signal_low": post_low,
                    "post_signal_volume_ratio": round(post_volume_ratio, 4),
                    "price": series[-1]["close"],
                }
            )
    return sorted(
        results,
        key=lambda row: (
            STATE_ORDER[row["bottom_volume_state"]],
            int(row["bottom_confirmation_age_days"] or 999),
            int(row["bottom_signal_age_days"]),
            row["code"],
        ),
    )


def write_csv(rows: list[dict[str, Any]], output: Path | None) -> None:
    stream = output.open("w", encoding="utf-8", newline="") if output else sys.stdout
    try:
        writer = csv.DictWriter(stream, fieldnames=OUTPUT_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    finally:
        if output:
            stream.close()


def sample_series(code: str, state: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for index in range(20):
        rows.append(
            {
                "date": f"2026-01-{index + 1:02d}", "code": code, "name": state,
                "open": 100, "high": 120, "low": 99, "close": 100,
                "volume": 100, "volume_1430": 85, "turnover_rate_1430": 1.7,
            }
        )
    rows.append(
        {
            "date": "2026-01-21", "code": code, "name": state,
            "open": 99, "high": 102, "low": 98, "close": 101,
            "volume": 300, "volume_1430": 255, "turnover_rate_1430": 3.4,
        }
    )
    rows.append(
        {
            "date": "2026-01-22", "code": code, "name": state,
            "open": 100, "high": 101, "low": 99, "close": 100,
            "volume": 200, "volume_1430": 170, "turnover_rate_1430": 2.55,
        }
    )
    if state == "confirmed":
        rows.append(
            {
                "date": "2026-01-23", "code": code, "name": state,
                "open": 101, "high": 104, "low": 100, "close": 103,
                "volume": 210, "volume_1430": 178.5, "turnover_rate_1430": 2.55,
            }
        )
    elif state == "invalid":
        rows[-1]["low"] = 97
    elif state == "expired":
        for day in range(23, 26):
            rows.append(
                {
                    "date": f"2026-01-{day}", "code": code, "name": state,
                    "open": 100, "high": 101, "low": 99, "close": 100,
                    "volume": 200, "volume_1430": 170,
                    "turnover_rate_1430": 2.55,
                }
            )
    return rows


def self_test() -> None:
    rows: list[dict[str, Any]] = []
    for code, state in (
        ("600001", "confirmed"), ("600002", "pending"),
        ("600003", "invalid"), ("600004", "expired"),
    ):
        rows.extend(sample_series(code, state))
    results = scan(rows)
    by_code = {row["code"]: row for row in results}
    assert by_code["600001"]["bottom_volume_state"] == "confirmed"
    assert by_code["600001"]["bottom_confirm_date"] == "2026-01-23"
    assert by_code["600002"]["bottom_volume_state"] == "pending"
    assert by_code["600003"]["bottom_volume_state"] == "invalid"
    assert by_code["600004"]["bottom_volume_state"] == "expired"
    assert by_code["600001"]["volume_ratio_5d"] == 3.0
    assert by_code["600001"]["projected_volume_ratio_5d"] == 3.0
    assert by_code["600001"]["volume_1430_share_median_20d"] == 0.85
    assert by_code["600001"]["bottom_signal_turnover_rate"] == 4.0

    signal_only = sample_series("600005", "pending")[:21]
    signal_only[-1]["volume"] = 900
    projected = scan(signal_only)
    assert len(projected) == 1
    assert projected[0]["projected_volume_ratio_5d"] == 3.0
    # D0 close is 101. Candle colour depends on the open, not the prior close.
    signal_only[-2]["close"] = 102
    assert scan(signal_only)[0]["bottom_volume_state"] == "signal"
    signal_only[-2]["close"] = 100
    for opening in (101, 101.5):
        signal_only[-1]["open"] = opening
        assert not scan(signal_only)
    print("self-test passed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path, help="long-format daily OHLCV CSV")
    parser.add_argument("--output", type=Path, help="write signal-state CSV here")
    parser.add_argument("--lookback", type=int, default=20, help="signal days to scan")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.input:
        parser.error("input CSV is required unless --self-test is used")
    with args.input.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = sorted(REQUIRED_FIELDS.difference(reader.fieldnames or []))
        if missing:
            parser.error("missing fields: " + ",".join(missing))
        rows = list(reader)
    write_csv(scan(rows, args.lookback), args.output)


if __name__ == "__main__":
    main()
