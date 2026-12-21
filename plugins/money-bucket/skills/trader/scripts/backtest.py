"""Daily, long-only, next-open backtest for a single instrument."""
from statistics import mean

from common import day, decimal, fee_rates, fields, label, money, number, performance, rows, run


def rsi(closes, period):
    values = [None] * len(closes)
    gains = losses = 0.0
    for i in range(1, len(closes)):
        change = closes[i] - closes[i-1]
        if i <= period:
            gains += max(change, 0) / period
            losses += max(-change, 0) / period
        else:
            gains = (gains * (period-1) + max(change, 0)) / period
            losses = (losses * (period-1) + max(-change, 0)) / period
        if i >= period:
            values[i] = 100*gains/(gains+losses) if gains+losses else 50.0
    return values


def signals(strategy, bars):
    fields(strategy, ['kind'], 'strategy', ['fast', 'slow', 'period', 'radius'])
    kind = strategy['kind']
    if kind == 'signals':
        fields(strategy, ['kind'], 'strategy')
        return [r['signal'] for r in bars], 0
    closes = [b['close'] for b in bars]
    result = ['hold'] * len(bars)
    if kind == 'ma_cross':
        fields(strategy, ['kind', 'fast', 'slow'], 'strategy')
        fast = number(strategy['fast'], 'strategy.fast', 1, integer=True)
        slow = number(strategy['slow'], 'strategy.slow', fast+1, integer=True)
        previous = None
        for i in range(slow, len(bars)+1):
            spread = mean(closes[i-fast:i]) - mean(closes[i-slow:i])
            if previous is not None:
                if previous <= 0 < spread:
                    result[i-1] = 'buy'
                elif previous >= 0 > spread:
                    result[i-1] = 'sell'
            previous = spread
        return result, slow
    if kind != 'rsi_divergence':
        raise ValueError(f"strategy.kind: expected ma_cross, rsi_divergence or signals, got {kind!r}")
    fields(strategy, ['kind', 'period', 'radius'], 'strategy')
    period = number(strategy['period'], 'strategy.period', 2, integer=True)
    radius = number(strategy['radius'], 'strategy.radius', 1, integer=True)
    osc = rsi(closes, period)
    low = high = None
    for i in range(max(period, radius), len(closes)-radius):
        neighbors = closes[i-radius:i] + closes[i+1:i+radius+1]
        # A pivot at i is only observable at the close of i + radius.
        if closes[i] < min(neighbors):
            if low is not None and closes[i] < closes[low] and osc[i] > osc[low]:
                result[i+radius] = 'buy'
            low = i
        if closes[i] > max(neighbors):
            if high is not None and closes[i] > closes[high] and osc[i] < osc[high]:
                result[i+radius] = 'sell'
            high = i
    return result, max(period, radius) + radius


def simulate(bars, decisions, start, initial, lot, rates):
    buy, sell = rates
    cash = peak = decimal(initial)
    peak_day = bars[start]['date']
    worst = 0.0
    drawdown_start = drawdown_end = None
    quantity = 0
    position = None
    trades, missed, curve = [], [], []
    for i in range(start, len(bars)):
        bar = bars[i]
        action = decisions[i-1] if i > start else 'hold'
        if (action == 'buy' and not quantity) or (action == 'sell' and quantity):
            event = dict(signal_date=bars[i-1]['date'], date=bar['date'], action=action)
            if not bar['can_' + action]:
                missed.append(dict(event, reason='blocked_at_open'))
            elif action == 'buy':
                per_lot = lot * decimal(bar['open']) * buy
                quantity = int(cash // per_lot) * lot
                if quantity:
                    cost = quantity * decimal(bar['open']) * buy
                    cash -= cost
                    position = dict(entry_signal=event['signal_date'], entry=bar['date'],
                                    entry_open=bar['open'], quantity=quantity, cost=cost)
                else:
                    missed.append(dict(event, reason='insufficient_cash'))
            else:
                proceeds = quantity * decimal(bar['open']) * sell
                trades.append(dict(position, exit_signal=event['signal_date'], exit=bar['date'],
                                   exit_open=bar['open'], proceeds=money(proceeds),
                                   pnl=money(proceeds-position['cost'])))
                cash += proceeds
                quantity = 0
                position = None
        equity = cash + quantity * decimal(bar['close'])
        curve.append(dict(date=bar['date'], equity=money(equity), shares=quantity))
        if equity > peak:
            peak, peak_day = equity, bar['date']
        drawdown = 1 - equity / peak
        if drawdown > worst:
            worst, drawdown_start, drawdown_end = drawdown, peak_day, bar['date']
    if position:
        position['unrealized'] = money(quantity * decimal(bars[-1]['close']) - position['cost'])
    for p in trades + ([position] if position else []):
        p['cost'] = money(p['cost'])
    stats = performance([p['pnl'] for p in trades])
    stats.update(return_pct=round(100*float(equity/decimal(initial)-1), 4),
                 max_drawdown_pct=round(100*float(worst), 4),
                 drawdown_from=drawdown_start, drawdown_to=drawdown_end,
                 ending_equity=money(equity), cash=money(cash), signals=sum(
                     sig != 'hold' for sig in decisions[start:]))
    return dict(summary=stats, closed=trades, open_position=position, missed=missed,
                last_close_signal=decisions[-1], curve=curve)


def evaluate(data):
    """Simulate one long position at a time, without using the signal day's close as a fill."""
    fields(data, ['symbol', 'start', 'cash', 'lot', 'costs', 'strategy', 'bars'], 'input')
    symbol = label(data['symbol'], 'symbol')
    initial = number(data['cash'], 'cash', positive=True)
    lot = number(data['lot'], 'lot', positive=True, integer=True)
    rates = fee_rates(data['costs'])
    start_date = day(data['start'], 'start')
    bars = rows(data['bars'], 'bars')
    strategy = data['strategy']
    if not isinstance(strategy, dict):
        raise ValueError(f"strategy: expected object, got {strategy!r}")
    required = ['date', 'open', 'close', 'can_buy', 'can_sell']
    if strategy.get('kind') == 'signals':
        required.append('signal')
    dates = []
    for i, b in enumerate(bars):
        key = f'bars[{i}]'
        fields(b, required, key)
        date = day(b['date'], key+'.date')
        if dates and date <= dates[-1]:
            raise ValueError(f"{key}.date: expected later than {dates[-1]}, got {date}")
        dates.append(date)
        number(b['open'], key+'.open', positive=True)
        number(b['close'], key+'.close', positive=True)
        for side in ('can_buy', 'can_sell'):
            if type(b[side]) is not bool:
                raise ValueError(f"{key}.{side}: expected boolean, got {b[side]!r}")
        if 'signal' in b and b['signal'] not in ('buy', 'sell', 'hold'):
            raise ValueError(f"{key}.signal: expected buy, sell or hold, got {b['signal']!r}")
    if start_date not in dates:
        raise ValueError(f"start: expected one of the supplied trading dates, got {start_date}")
    start = dates.index(start_date)
    decisions, warmup = signals(strategy, bars)
    if start < warmup:
        raise ValueError(f"start: {start} earlier bars, need at least {warmup} for {strategy['kind']}")
    if start == len(bars)-1:
        raise ValueError(f"start: {start_date} has no subsequent bar to execute a signal")
    result = simulate(bars, decisions, start, initial, lot, rates)
    # Benchmark buys at the same first eligible open after the evaluation starts.
    baseline = simulate(bars, ['buy']*len(bars), start, initial, lot, rates)
    result.update(symbol=symbol, start=start_date, end=dates[-1], strategy=strategy,
                  costs=data['costs'], initial_cash=initial, lot=lot,
                  buy_hold=dict(return_pct=baseline['summary']['return_pct'],
                                max_drawdown_pct=baseline['summary']['max_drawdown_pct'],
                                entry=baseline['open_position']['entry'] if baseline['open_position'] else None))
    return result


if __name__ == '__main__':
    run(evaluate)
