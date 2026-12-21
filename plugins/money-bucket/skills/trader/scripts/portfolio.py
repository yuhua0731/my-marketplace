"""Unlevered portfolio exposure, correlation and stress scenarios."""
from itertools import combinations
from math import sqrt
from statistics import mean

from common import day, decimal, fields, label, number, run


def checked_series(values, name):
    if not isinstance(values, dict) or not values:
        raise ValueError(f'{name}: expected a nonempty date-to-return object, got {values!r}')
    for date, value in values.items():
        day(date, name)
        number(value, f'{name}.{date}', -100)
    return values


def relationship(x, y):
    dates = sorted(x.keys() & y.keys())
    result = dict(observations=len(dates), correlation=None, beta=None)
    if len(dates) < 3:
        return result
    a = [x[t] for t in dates]
    b = [y[t] for t in dates]
    mx, my = mean(a), mean(b)
    xx = sum((u-mx)**2 for u in a)
    yy = sum((v-my)**2 for v in b)
    xy = sum((u-mx)*(v-my) for u,v in zip(a,b))
    if xx > 0 and yy > 0:
        result['correlation'] = round(xy/sqrt(xx*yy), 5)
    if yy > 0:
        result['beta'] = round(xy/yy, 5)
    return result


def weights_ok(weights, where):
    for symbol, v in weights.items():
        number(v, f'{where}.{symbol}', 0, 100)
    total = sum(map(decimal, weights.values()))
    if total != 100:
        raise ValueError(f'{where}: weights including cash must total 100%, got {total}%')


def evaluate(data):
    """Compare account exposures before and after a proposed rebalance."""
    fields(data, ['total_value', 'cash_pct', 'positions'], 'input',
           ['sectors', 'market_returns_pct', 'target_pct', 'loss_budget_pct'])
    capital = number(data['total_value'], 'total_value', positive=True)
    sectors = data.get('sectors', {})
    if not isinstance(sectors, dict):
        raise ValueError(f"sectors: expected symbol-to-sector object, got {sectors!r}")
    for s, v in sectors.items():
        label(s, 'sectors key')
        label(v, 'sectors.' + s)
    weights = {'CASH': data['cash_pct']}
    sources, history = {}, {}
    if not isinstance(data['positions'], list):
        raise ValueError(f"positions: expected array, got {data['positions']!r}")
    for i, p in enumerate(data['positions']):
        key = f'positions[{i}]'
        fields(p, ['symbol', 'weight_pct', 'underlying_pct'], key, ['returns_pct'])
        name = label(p['symbol'], key+'.symbol')
        if name in weights:
            raise ValueError(f"{key}.symbol: duplicate or reserved symbol {name!r}")
        weights[name] = number(p['weight_pct'], key+'.weight_pct', 0, 100)
        look = p['underlying_pct']
        if not isinstance(look, dict):
            raise ValueError(f"{key}.underlying_pct: expected object, got {look!r}")
        for asset, pct in look.items():
            label(asset, key+'.underlying_pct key')
            number(pct, f'{key}.underlying_pct.{asset}', 0, 100)
        total = sum(map(decimal, look.values()))
        if total > 100:
            raise ValueError(f"{key}.underlying_pct: expected sum <= 100, got {total}")
        sources[name] = look
        if 'returns_pct' in p:
            history[name] = checked_series(p['returns_pct'], key+'.returns_pct')
    weights_ok(weights, 'input')
    pairs = []
    for x,y in combinations(sources, 2):
        r = relationship(history.get(x, {}), history.get(y, {}))
        pairs.append(dict(pair=[x,y], observations=r['observations'], correlation=r['correlation']))
    market = checked_series(data['market_returns_pct'], 'market_returns_pct') if 'market_returns_pct' in data else {}
    betas = {s: relationship(history.get(s, {}), market) for s in sources}

    def scenario(w):
        net = 100 - w['CASH']
        detail, sector = {}, {}
        for symbol, look in sources.items():
            if w[symbol] == 0:
                continue
            for asset, pct in look.items():
                weight = w[symbol] * pct / 100
                detail.setdefault(asset, {})[symbol] = weight
                if asset in sectors:
                    k = sectors[asset]
                    sector[k] = sector.get(k, 0) + weight
        combined = {k:round(sum(v.values()), 6) for k,v in detail.items()}
        overlap = {k:v for k,v in detail.items() if sum(x>0 for x in v.values()) > 1}
        missing = [s for s in sources if w[s] > 0 and betas[s]['beta'] is None]
        impact = None if missing else sum(-.2*w[s]*betas[s]['beta'] for s in sources if w[s] > 0)
        return dict(weights_pct=w, underlying_pct=combined, overlap_sources_pct=overlap,
                    sectors_pct={k:round(v,6) for k,v in sector.items()},
                    unclassified_pct=round(max(0, net-sum(sector.values())),6),
                    untraced_pct=round(sum(w[s]*float(100-sum(map(decimal, v.values())))/100
                                           for s,v in sources.items()),6),
                    uniform_shock_pct=round(-.2*net,6),
                    uniform_shock_pnl=round(-.2*net*capital/100,2),
                    market_beta_shock_pct=round(impact,6) if impact is not None else None,
                    market_beta_shock_pnl=round(impact*capital/100,2) if impact is not None else None,
                    missing_beta=missing)

    out = dict(before=scenario(weights), pairs=pairs, market_links=betas,
               shock_pct=-20, total_value=capital)
    if 'target_pct' in data:
        target = data['target_pct']
        fields(target, weights.keys(), 'target_pct')
        weights_ok(target, 'target_pct')
        out['after'] = scenario(target)
        out['value_changes'] = {s:round((target[s]-w)*capital/100,2) for s,w in weights.items()}
    if 'loss_budget_pct' in data:
        budget = number(data['loss_budget_pct'], 'loss_budget_pct', 0, 100)
        out['min_cash_pct_uniform_shock'] = round(max(0, 100-budget/.2), 6)
    return out


if __name__ == '__main__':
    run(evaluate)
