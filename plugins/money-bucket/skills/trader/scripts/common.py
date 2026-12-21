"""Local JSON boundary and realized-trade metrics for the trader skills."""
import argparse
import json
import math
import sys
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from statistics import mean


def fields(obj, required, where, optional=()):
    if not isinstance(obj, dict):
        raise ValueError(f"{where}: expected object, got {obj!r}")
    missing = set(required) - obj.keys()
    extra = obj.keys() - set(required) - set(optional)
    if missing or extra:
        raise ValueError(f"{where}: missing {sorted(missing)}, unexpected {sorted(extra)}")


def number(x, label, minimum=None, maximum=None, *, positive=False, integer=False):
    if type(x) not in (int, float) or not math.isfinite(x) or (integer and type(x) is not int):
        raise ValueError(f"{label}: expected finite {'integer' if integer else 'number'}, got {x!r}")
    if positive and x <= 0:
        raise ValueError(f"{label}: expected > 0, got {x!r}")
    if (minimum is not None and x < minimum) or (maximum is not None and x > maximum):
        raise ValueError(f"{label}: expected {minimum}..{maximum}, got {x!r}")
    return x


def label(x, where):
    if not isinstance(x, str) or not x.strip() or x != x.strip():
        raise ValueError(f"{where}: expected nonempty trimmed string, got {x!r}")
    return x


def day(x, where):
    try:
        if not isinstance(x, str) or date.fromisoformat(x).isoformat() != x:
            raise ValueError
    except ValueError as exc:
        raise ValueError(f"{where}: expected YYYY-MM-DD, got {x!r}") from exc
    return x


def rows(items, where):
    if not isinstance(items, list) or not items:
        raise ValueError(f"{where}: expected nonempty array, got {items!r}")
    return items


def decimal(x):
    return Decimal(str(x))


def money(x):
    return float(x.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def fee_rates(obj):
    fields(obj, ('buy_bps', 'sell_bps', 'slippage_bps'), 'costs')
    for key, value in obj.items():
        number(value, 'costs.' + key, 0, 10000)
    buy, sell = [(decimal(obj[side + '_bps']) + decimal(obj['slippage_bps'])) / 10000
                 for side in ('buy', 'sell')]
    if max(buy, sell) >= 1:
        raise ValueError(f"costs: expected fee + slippage < 10000 bps per side, got {obj!r}")
    return 1 + buy, 1 - sell


def performance(pnl):
    wins = [v for v in pnl if v > 0]
    losses = [-v for v in pnl if v < 0]
    return dict(trades=len(pnl), wins=len(wins), losses=len(losses),
                flat=len(pnl)-len(wins)-len(losses), net=round(sum(pnl), 2),
                win_rate_pct=round(100*len(wins)/len(pnl), 4) if pnl else None,
                mean_win_to_mean_loss=round(mean(wins)/mean(losses), 4) if wins and losses else None,
                profit_factor=round(sum(wins)/sum(losses), 4) if losses else None)


def unique_object(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f"duplicate JSON key {k!r}")
        obj[k] = v
    return obj


def run(calculate):
    parser = argparse.ArgumentParser(description=calculate.__doc__)
    parser.add_argument("input", help="UTF-8 JSON file or - for stdin")
    args = parser.parse_args()
    try:
        if args.input == '-':
            data = json.load(sys.stdin, object_pairs_hook=unique_object)
        else:
            with open(args.input, encoding='utf-8-sig') as f:
                data = json.load(f, object_pairs_hook=unique_object)
        result = json.dumps(calculate(data), ensure_ascii=False, allow_nan=False)
    except (OSError, ValueError, OverflowError) as error:
        parser.error(str(error))
    print(result)
