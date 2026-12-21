"""Analyze normalized closed trades, keeping uncertain and open records separate."""
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

from common import fields, label, number, performance, rows, run


def timestamp(value, where):
    fmt = '%Y-%m-%d %H:%M:%S'
    try:
        if not isinstance(value, str) or datetime.strptime(value, fmt).strftime(fmt) != value:
            raise ValueError
    except ValueError as exc:
        raise ValueError(f'{where}: expected YYYY-MM-DD HH:MM:SS, got {value!r}') from exc
    return value


def evaluate(data):
    """Summarize the last N closed round trips and evidence-backed deviations."""
    fields(data, ['trades'], 'input', ['limit'])
    limit = number(data.get('limit', 20), 'limit', positive=True, integer=True)
    ids, closed, pending = set(), [], []
    categories = ('planned', 'changed', 'unverified')
    for i, t in enumerate(rows(data['trades'], 'trades')):
        key = f'trades[{i}]'
        fields(t, ['id', 'symbol', 'entry_time', 'entry', 'quantity', 'exit_time', 'exit', 'fees',
                   'plan', 'evidence', 'tags'], key, ['planned_net', 'kind', 'available_before'])
        tid = label(t['id'], key+'.id')
        if tid in ids:
            raise ValueError(f'{key}.id: duplicate {tid!r}')
        ids.add(tid)
        label(t['symbol'], key+'.symbol')
        timestamp(t['entry_time'], key+'.entry_time')
        number(t['entry'], key+'.entry', positive=True)
        number(t['quantity'], key+'.quantity', integer=True, positive=True)
        number(t['fees'], key+'.fees', 0)
        kind = t.get('kind', 'long')
        if kind not in ('long', 'buy_first_t', 'sell_first_t'):
            raise ValueError(f"{key}.kind: expected long, buy_first_t or sell_first_t, got {kind!r}")
        if kind != 'long':
            if 'available_before' not in t:
                raise ValueError(f"{key}.available_before: prior sellable quantity required for {kind}")
            number(t['available_before'], key+'.available_before', t['quantity'], integer=True)
        elif 'available_before' in t:
            raise ValueError(f"{key}.available_before: specify a T trade for sellable inventory")
        if t['plan'] not in categories:
            raise ValueError(f"{key}.plan: expected {categories}, got {t['plan']!r}")
        tags = t['tags']
        if not isinstance(tags, list):
            raise ValueError(f"{key}.tags: expected array, got {tags!r}")
        for tag in tags:
            label(tag, key+'.tags')
        if len(tags) != len(set(tags)):
            raise ValueError(f"{key}.tags: duplicate tags {tags!r}")
        if t['plan'] != 'unverified' or tags or t['evidence'] is not None:
            label(t['evidence'], key+'.evidence')
        if t['exit_time'] is None and t['exit'] is None:
            if 'planned_net' in t:
                raise ValueError(f"{key}.planned_net: unavailable for an open trade")
            pending.append(tid)
            continue
        if timestamp(t['exit_time'], key+'.exit_time') < t['entry_time']:
            raise ValueError(f"{key}.exit_time: {t['exit_time']} precedes {t['entry_time']}")
        number(t['exit'], key+'.exit', positive=True)
        if kind != 'long' and t['exit_time'][:10] != t['entry_time'][:10]:
            raise ValueError(f"{key}.exit_time: expected same-day T, got {t['exit_time']!r}")
        if 'planned_net' in t:
            number(t['planned_net'], key+'.planned_net')
            if t['plan'] != 'changed':
                raise ValueError(f"{key}.planned_net: only valid for a documented change")
        gross = (Decimal(str(t['exit'])) - Decimal(str(t['entry']))) * t['quantity']
        if kind == 'sell_first_t':
            gross = -gross
        pnl = (gross - Decimal(str(t['fees']))).quantize(Decimal('.01'), rounding=ROUND_HALF_UP)
        closed.append(dict(t, kind=kind, pnl=float(pnl)))
    closed.sort(key=lambda x: (x['exit_time'], x['id']), reverse=True)
    sample = closed[:limit]
    by_tag = defaultdict(list)
    for t in sample:
        for tag in t['tags']:
            by_tag[tag].append(t)
    paired = [t for t in sample if 'planned_net' in t]
    return dict(closed_available=len(closed), open_ids=pending,
                summary=performance([t['pnl'] for t in sample]),
                by_plan={c:performance([t['pnl'] for t in sample if t['plan']==c])
                         for c in categories},
                by_kind={k:performance([t['pnl'] for t in sample if t['kind']==k])
                         for k in sorted({t['kind'] for t in sample})},
                repeated={k:dict(ids=[t['id'] for t in ts],
                                 **performance([t['pnl'] for t in ts]))
                          for k,ts in by_tag.items() if len(ts)>=2},
                matched=len(paired),
                actual_minus_planned=round(sum(t['pnl']-t['planned_net'] for t in paired),2)
                if paired else None, recent=sample)


if __name__ == '__main__':
    run(evaluate)
