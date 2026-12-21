"""Long-only payoff estimates using all-in proportional costs."""
from common import decimal, fee_rates, fields, label, money, number, rows, run


def evaluate(data):
    """Compare the net risk and reward of alternative long entries."""
    fields(data, ('costs', 'plans'), 'input')
    buy, sell = fee_rates(data['costs'])
    result = []
    for i, p in enumerate(rows(data['plans'], 'plans')):
        key = f'plans[{i}]'
        fields(p, ('id', 'entry', 'stop', 'target', 'quantity'), key)
        name = label(p['id'], key+'.id')
        if any(r['id'] == name for r in result):
            raise ValueError(f'{key}.id: duplicate {name!r}')
        size = number(p['quantity'], key+'.quantity', positive=True, integer=True)
        entry, stop, target = [number(p[k], key+'.'+k, positive=True)
                               for k in ('entry', 'stop', 'target')]
        if not stop < entry < target:
            raise ValueError(f'{key}: expected stop < entry < target, got {stop}, {entry}, {target}')
        cost = decimal(entry) * buy * size
        risk = cost - decimal(stop) * sell * size
        reward = decimal(target) * sell * size - cost
        result.append(dict(id=name, cost=money(cost), risk=money(risk),
                           reward=money(reward), reward_to_risk=round(float(reward/risk), 4),
                           breakeven_win_pct=round(100*float(risk/(risk+reward)), 4) if reward > 0 else None,
                           covers_costs=reward > 0))
    return result


if __name__ == '__main__':
    run(evaluate)
