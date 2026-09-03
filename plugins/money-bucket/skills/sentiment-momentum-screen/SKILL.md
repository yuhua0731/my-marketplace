---
name: sentiment-momentum-screen
description: "Screen A-share short-term sentiment and momentum candidates in three distinct windows: after the opening auction, around 14:00 before the close, or after the close for next-day auction plans. Use for 情绪动量选股、竞价后强势股、开盘后赌高走或封板、14点潜伏次日高开、盘后筛次日竞价连板候选；do not use for conservative tail-session watchlists, generic pattern scans, long-term value selection, or guaranteed limit-up predictions."
---

# 情绪动量选股

这是高波动短线候选生成器。三个时段是**并列信号**，不是状态机，也不要求同一只股票依次通过。目标栏可以写“次日高开”或“当日高走/封板”，但不得把目标写成预测结果。

开始前读取[证据规范](../../references/evidence-policy.md)、[市场数据契约](../../references/market-data-contract.md)、[执行约束](../../references/a-share-market-rules.md)、[通用输出契约](../../references/common-output-contract.md)和[三时段规则](references/mode-rules.md)。处理Yu的实盘请求时，再读取`/Users/huayu/Documents/Obsidian Vault/理财ObsidianVault/11-交易规则.md`最新版本；其中当日禁做板块、价格、仓位和次数上限覆盖本技能默认值。

## 先选择唯一时段

- **竞价后**：09:35–09:45，用已完成的开盘5分钟数据选股；确认后才讨论当日开盘后试仓，目标是当日高走或封板。
- **收盘前**：13:55–14:20，冻结在请求时刻，只用此前数据；条件持续到实际成交前才讨论当日试仓，目标是次日高开。
- **盘后**：15:10以后，用完整收盘数据生成次日竞价候选；当晚不产生买入动作，次日09:25用同一路径的`auction-confirm`复核，目标是次日封板。

用户未指明时，根据北京时间和交易状态选择；先以交易所交易日历核验并把来源传给脚本，休市日保持安静。不在有效窗口时只做最近完整时点复盘。不得把盘后数据偷用于14点历史重跑，也不得把09:35以后的走势用于竞价回测。

## 股票池与共同底线

1. 默认沪深主板普通A股；创业板、科创板、北交所只有用户明确要求时另设涨跌幅和风险阈值。
2. 排除ST/*ST、退市整理、停牌、上市不足60个交易日、不可成交一字板。默认股价不高于50元、当日成交额不低于2亿元；最新规则有更严值时从严。
3. 距MA5超过10%、近3日超过20%或近5日超过35%视为过热，不进入可执行名单；三连板及以上默认不追。
4. 交易所或公司已披露的重点监控、停牌核查风险、异常波动余量不足、调查处罚、重大减持窗口、业绩雷或其他重大不利事项，任一成立即`vetoed`。
5. 最新年报和最新一期扣非利润均为正才通过基本面执行门槛。亏损、转亏或关键财务数据缺失的技术命中只列`watch_only`，不得提示实盘买入；不把题材叙事当作盈利证据。
6. 必须属于活跃题材的前三辨识度/梯队标的，并具有近10日涨停记忆、当日涨停或有效突破之一。板块普涨但个股不领先，不入池。
7. 同一股票命中多个时段只保留当前时段结论；同一行业只保留一只。默认输出1只主候选、最多2只备选，不为凑数放宽阈值。

## 三时段执行

### 竞价后：开盘后试仓

先确认前一日已有强势结构或涨停记忆，再检查开盘幅度、竞价成交占比、首个5分钟相对VWAP、前收和板块强度。09:35前缺首根完整5分钟K线时标记`pending_open`，不能提示买入。

仅当[三时段规则](references/mode-rules.md)中的核心门槛全部满足且质量项至少8/10时，标记`conditional_entry`。实际成交前若跌回前收、跌破VWAP、板块转弱或开盘缺口快速回补，改为`opening_failure`或`no_trade`。买入后受T+1约束，不能用“盘中止损”掩盖当日无法卖出的风险。

### 收盘前：14点试仓

重点检查个股相对强度、13:30后VWAP承接、截止位置、尾段量价、板块宽度和短线乖离。14:20以后才突然拉升、尾盘爆量滞涨或靠收盘集合竞价偷袭，不追。

核心门槛全部满足且质量项至少10/13时，才标记`conditional_entry`；信号只在13:55–14:20有效，并须在成交前复核。次日若未高开或开盘5分钟跌回前收/VWAP下方，视为开盘失败并进入退出复核，不把隔夜目标改成长线持有理由。

### 盘后：次日竞价计划

用完整日K寻找“近期涨停记忆＋放量强于指数＋短均线强势＋板块梯队靠前”的突破或三金叉路线。核心门槛全部满足且质量项至少9/12时，只标记`candidate_next_auction`。

次日09:25重新核验：开盘幅度默认+1%至+5.5%，竞价成交额为前一日成交额的8%–25%，非一字板，板块竞价未明显转弱，且无新增利空。全部满足才可把状态改为`conditional_entry`；高开超过5.5%、低于+1%、竞价量不足/过热、个股或板块明显弱转强失败，均为`no_trade`。这是有条件的竞价计划，不是前一晚预约盲买。

## 可复现筛选

输入字段和百分比口径见[数据契约](references/data-contract.md)。

```bash
python3 ../../scripts/screen_sentiment_momentum.py candidates.csv \
  --mode post-auction --as-of 2026-09-03T09:36:00+08:00 \
  --data-as-of 2026-09-03T09:35:00+08:00 --source SOURCE \
  --adjustment forward --benchmark 沪深主板 --trading-day true \
  --calendar-source EXCHANGE_CALENDAR --output ranked.csv

python3 ../../scripts/screen_sentiment_momentum.py candidates.csv \
  --mode pre-close --as-of 2026-09-03T14:00:00+08:00 \
  --data-as-of 2026-09-03T14:00:00+08:00 --source SOURCE \
  --adjustment forward --benchmark 沪深主板 --trading-day true \
  --calendar-source EXCHANGE_CALENDAR --output ranked.csv

python3 ../../scripts/screen_sentiment_momentum.py candidates.csv \
  --mode post-close --as-of 2026-09-03T15:20:00+08:00 \
  --data-as-of 2026-09-03T15:00:00+08:00 --source SOURCE \
  --adjustment forward --benchmark 沪深主板 --trading-day true \
  --calendar-source EXCHANGE_CALENDAR --output ranked.csv

python3 ../../scripts/screen_sentiment_momentum.py auction.csv \
  --mode post-close --phase auction-confirm \
  --as-of 2026-09-04T09:26:00+08:00 \
  --data-as-of 2026-09-04T09:25:00+08:00 --source SOURCE \
  --adjustment forward --benchmark 沪深主板 --trading-day true \
  --calendar-source EXCHANGE_CALENDAR --output confirmed.csv
```

脚本状态是当下判定，可以直接跳转，不保留“必须先经过上一阶段”的含义。若临时调整阈值，必须同时展示默认值、新值和原因；不得为了得到候选反向调参。

## 输出

先给市场情绪和板块承载结论，再给候选：

| 状态 | 代码/名称 | 时段 | 触发路线 | 质量项 | 核心门槛 | 板块梯队 | 基本面门槛 | 监管/公告 | 执行窗口 | 失效条件 | T+1成交后预案 | 试仓上限 | 目标情景 |
|---|---|---|---|---:|---|---|---|---|---|---|---|---:|---|

另列被否决或接近命中的股票及原因、数据截止时点、复权口径、全市场数量、初筛数量和数据缺口。只有`conditional_entry`可讨论试仓；仍须遵守最新仓位纪律，默认100股且不自动下单。禁止“必板”“庄家抢筹”“明天一定高开”等措辞。
