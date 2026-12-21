"""Run locally with python3 -B test_trader.py. Uses synthetic data only."""
import json
import subprocess
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

import backtest
import journal
import payoff
import portfolio

FEES = dict(buy_bps=1, sell_bps=6, slippage_bps=2)


def case():
    prices = [(9, 10, 'buy'), (10, 11, 'sell'), (11, 11, 'buy'), (12, 10, 'sell'), (10, 11, 'hold')]
    bars = [dict(date=f'2026-12-{14+i}', open=o, close=c, can_buy=i!=3, can_sell=True,
                 signal=s) for i,(o,c,s) in enumerate(prices)]
    return dict(symbol='A', start='2026-12-14', cash=10000, lot=100,
                costs=FEES.copy(), strategy={'kind':'signals'}, bars=bars)


def account():
    return dict(total_value=100000, cash_pct=20, loss_budget_pct=10, positions=[
        dict(symbol='A', weight_pct=40, underlying_pct={'A':100}),
        dict(symbol='B', weight_pct=40, underlying_pct={'A':25,'C':50})],
        target_pct={'A':10,'B':40,'CASH':50})


def record(i):
    date1 = date(2026, 11, 1) + timedelta(days=i)
    return dict(id=str(i), symbol='A', quantity=100, entry=10, exit=11, fees=1,
                entry_time=str(date1)+' 09:45:00',
                exit_time=str(date1+timedelta(days=1))+' 10:00:00',
                plan='unverified', evidence=None, tags=[])


class TestTrader(unittest.TestCase):
    def test_payoff(self):
        plan = dict(id='a', entry=10, stop=9.5, target=11, quantity=100)
        p = payoff.evaluate(dict(costs=FEES, plans=[plan]))[0]
        self.assertEqual((p['risk'],p['reward'],p['reward_to_risk']), (51.06,98.82,1.9354))
        plan['target'] = 10.001
        self.assertFalse(payoff.evaluate(dict(costs=FEES, plans=[plan]))[0]['covers_costs'])
        plan['stop'] = 10
        with self.assertRaises(ValueError):
            payoff.evaluate(dict(costs=FEES, plans=[plan]))

    def test_next_open_blocked_and_drawdown(self):
        r = backtest.evaluate(case())
        self.assertEqual([row['shares'] for row in r['curve']], [0,900,0,0,0])
        self.assertEqual(r['missed'][0]['date'], '2026-12-17')
        self.assertEqual(r['summary']['net'], 889.38)
        self.assertEqual(r['summary']['max_drawdown_pct'], .0727)
        self.assertEqual(r['buy_hold']['return_pct'], 8.973)
        self.assertIsNone(r['summary']['mean_win_to_mean_loss'])

    def test_exact_lot(self):
        d = case()
        d['cash'] = 2400.72
        d['bars'][1]['open'] = 8
        self.assertEqual(backtest.evaluate(d)['closed'][0]['quantity'], 300)
        d['cash'] = 2400.71
        self.assertEqual(backtest.evaluate(d)['closed'][0]['quantity'], 200)

    def test_open_not_counted_as_win(self):
        d = case()
        d['bars'][2]['can_sell'] = False
        d['bars'][3]['signal'] = 'hold'
        d['bars'][-1]['signal'] = 'sell'
        r = backtest.evaluate(d)
        self.assertEqual(r['summary']['trades'], 0)
        self.assertIsNone(r['summary']['win_rate_pct'])
        self.assertEqual(r['open_position']['quantity'], 900)
        self.assertEqual(r['last_close_signal'], 'sell')

    def test_ma(self):
        bars = [{'close':c} for c in [5,4,3,5,6,3,2]]
        r,_ = backtest.signals(dict(kind='ma_cross', fast=2, slow=3), bars)
        # On bar four both averages are 4. Only bar five is strictly above.
        self.assertEqual(r, ['hold','hold','hold','hold','buy','sell','hold'])

    def test_rsi_waits_for_confirmation(self):
        bars = [{'close':c}for c in [10,9,8,10,7,9,11,9,12,10]]
        args = dict(kind='rsi_divergence', period=2, radius=1)
        sig,_ = backtest.signals(args,bars)
        self.assertEqual(sig[4:6], ['hold','buy'])
        self.assertEqual(sig[-1], 'sell')
        for i in range(1,len(bars)):
            self.assertEqual(backtest.signals(args,bars[:i])[0],sig[:i])

    def test_bad_time_and_incomplete_warmup(self):
        d = case()
        d['bars'][2]['date'] = d['bars'][1]['date']
        with self.assertRaisesRegex(ValueError, 'later than'):
            backtest.evaluate(d)
        d = case()
        d['strategy'] = dict(kind='ma_cross',fast=2,slow=3)
        for b in d['bars']:
            del b['signal']
        with self.assertRaisesRegex(ValueError,'earlier bars'):
            backtest.evaluate(d)

    def test_stress_overlap_and_beta_gap(self):
        r = portfolio.evaluate(account())
        self.assertEqual(r['before']['underlying_pct']['A'],50)
        self.assertEqual(r['before']['untraced_pct'],10)
        self.assertEqual(r['before']['uniform_shock_pnl'],-16000)
        self.assertEqual(r['after']['uniform_shock_pnl'],-10000)
        self.assertIsNone(r['before']['market_beta_shock_pnl'])
        self.assertEqual(r['min_cash_pct_uniform_shock'],50)
        self.assertEqual(r['value_changes']['A'],-30000)

    def test_aligned_dates(self):
        x={'d1':1,'d2':2,'d3':3,'d4':95}
        y={'d1':2,'d2':4,'d3':6,'d5':-53}
        self.assertEqual(portfolio.relationship(x,y),dict(correlation=1,beta=.5,observations=3))
        self.assertIsNone(portfolio.relationship(x,dict.fromkeys(y,2))['correlation'])

    def test_exact_weights_and_cash(self):
        d = account()
        d['positions'][1]['underlying_pct']={'A':1.01,'B':64.04,'C':34.95}
        self.assertEqual(portfolio.evaluate(d)['before']['untraced_pct'],0)
        d['positions'][1]['underlying_pct']['C']=34.96
        with self.assertRaisesRegex(ValueError,'expected sum'):
            portfolio.evaluate(d)
        cash = dict(total_value=3000,cash_pct=100,positions=[])
        self.assertEqual(portfolio.evaluate(cash)['before']['uniform_shock_pnl'],0)
        with self.assertRaises(ValueError):
            portfolio.evaluate(dict(cash,cash_pct=90))

    def test_latest_closed_only(self):
        trades=[record(i)for i in range(22)]+[dict(record(25),exit_time=None,exit=None)]
        r=journal.evaluate(dict(trades=trades))
        self.assertEqual((r['summary']['trades'], r['open_ids']), (20,['25']))
        self.assertEqual([r['recent'][i]['id'] for i in (0,-1)], ['21','2'])
        self.assertEqual(r['by_plan']['unverified']['net'],1980)

    def test_journal_turns(self):
        a=dict(record(2), entry_time='2026-11-04 09:45:00',plan='changed',evidence='ticket',
               kind='sell_first_t',available_before=100,tags=['early'],planned_net=-90)
        b=dict(a,id='3',kind='buy_first_t',planned_net=110)
        r=journal.evaluate(dict(trades=[a,b]))
        self.assertEqual(r['summary']['net'],-2)
        self.assertEqual(r['by_kind']['sell_first_t']['net'],-101)
        self.assertEqual(r['actual_minus_planned'],-22)
        self.assertEqual(r['repeated']['early']['trades'],2)
        for bad in [dict(a,available_before=0),dict(a,evidence=None),dict(a,quantity='100')]:
            with self.assertRaises(ValueError):
                journal.evaluate(dict(trades=[bad]))

    def test_bad_json_no_partial_output(self):
        for data in [dict(case(),cash='1000'),dict(case(),lot=True),dict(case(),unexpected=1)]:
            p = subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('backtest.py')),'-'],
                               input=json.dumps(data),text=True,capture_output=True)
            self.assertEqual((p.returncode,p.stdout),(2,''))
            self.assertIn('error:',p.stderr)


if __name__ == '__main__':
    unittest.main()
