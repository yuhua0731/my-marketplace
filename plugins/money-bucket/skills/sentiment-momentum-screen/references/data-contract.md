# 情绪动量筛选数据契约

`../../scripts/screen_sentiment_momentum.py`接收UTF-8 CSV。百分比字段使用百分点；占比字段使用0–1小数；价格使用同一复权口径。每次必须提供带时区的`--as-of`和`--data-as-of`；后者不得晚于前者，并同时提供`--source`、`--adjustment`、`--benchmark`、交易所日历核验后的`--trading-day`及`--calendar-source`。盘中快照必须同一交易日且延迟不超过2分钟；盘后必须是当日15:00完整快照。休市传`--trading-day false`，脚本静默退出。

## 通用字段

| 字段 | 含义 |
|---|---|
| `code`, `name`, `industry` | 六位代码、证券简称、统一分类口径的行业/题材去重键 |
| `price`, `liquidity_amount` | 截止价、流动性基准成交额（元） |
| `listed_days` | 已上市交易日数 |
| `is_st`, `is_suspended`, `at_limit`, `one_word` | 证券状态布尔值 |
| `bad_notice`, `regulatory_risk`, `reduction_risk`, `rule_excluded` | 截止时点的一票否决布尔值 |
| `annual_profit_positive`, `latest_deducted_profit_positive` | 最新年报净利、最新一期扣非净利是否为正 |
| `ma5_distance_pct`, `three_day_pct`, `five_day_pct` | 距MA5及近3/5日涨幅 |
| `consecutive_limit_count` | 截止完整交易日的连续涨停板数 |
| `relative_strength_pp` | 个股领先行业或合适宽基的百分点 |
| `sector_relative_strength_pp`, `sector_breadth`, `sector_rank` | 行业相对强度、上涨占比、个股在板块强度/辨识度排名 |

布尔值接受`true/false`、`1/0`、`yes/no`、`是/否`。代码会自动补足六位；脚本按代码判断主板，包含深市003段，非六位数字或非主板默认否决。比例字段必须在0–1；非有限数、负价格、`sector_rank<1`均记`data_incomplete`。`days_since_limit_up=999`表示近10日无涨停，不得用负数。

`liquidity_amount`按时段取值：竞价后使用前一完整交易日成交额；14点使用当日投影成交额；盘后使用当日最终成交额。它不等于竞价后当时仅成交5分钟的累计金额。`turnover_rate`只在14点和盘后模式必填。

## 竞价后字段

| 字段 | 含义 |
|---|---|
| `prior_day_strong_setup` | 前一日是否已满足涨停、放量突破、三金叉或盘后候选之一 |
| `auction_open_pct` | 今日开盘相对前收涨幅 |
| `auction_amount_prior_day_pct` | 竞价成交额/前一日成交额，百分点 |
| `first5_above_vwap_ratio` | 首5分钟采样在VWAP上方占比 |
| `price_vs_vwap_pct` | 截止价相对VWAP偏离 |
| `first5_close_vs_prev_close_pct` | 首根5分钟收盘相对前收涨幅 |
| `first5_low_vs_prev_close_pct` | 首5分钟最低价相对前收涨幅 |
| `first5_close_vs_open_pct` | 首根5分钟收盘相对开盘涨幅 |

09:25–09:35允许首5分钟字段留空，脚本输出`pending_open`；09:35后仍缺失时脚本输出`data_incomplete`。

## 收盘前字段

| 字段 | 含义 |
|---|---|
| `pct_change` | 截止时点当日涨幅 |
| `projected_volume_ratio_5d` | 按已交易分钟投影的全天量/前5日均量 |
| `close_location`, `upper_shadow_ratio` | 截止位置、上影占日内振幅 |
| `above_vwap_ratio` | 13:30后价格在VWAP上方的采样占比 |
| `price_vs_vwap_pct` | 截止价相对VWAP偏离 |
| `last30_return_pct`, `last30_volume_ratio` | 最近30分钟收益、相对过去20日同期中位数量比 |
| `above_prior_high`, `triple_cross_recent` | 是否站上前一日高点、三金叉是否近3日完成 |
| `days_since_limit_up` | 距最近涨停交易日数，0表示当日触板或涨停 |

## 盘后字段

| 字段 | 含义 |
|---|---|
| `pct_change`, `volume_ratio_5d` | 当日涨幅、成交量/前5日均量 |
| `close_location`, `upper_shadow_ratio` | 收盘位置、上影占振幅 |
| `above_prior_high`, `triple_cross_recent` | 收盘是否站上前一日高点、三金叉是否近3日完成 |
| `days_since_limit_up` | 距最近涨停交易日数 |
| `ma5_above_ma10` | 完整日K的MA5是否在MA10上方 |

盘后候选次日竞价复核使用`--phase auction-confirm`，还需`prior_post_close_candidate`、`auction_open_pct`、`auction_amount_prior_day_pct`、`auction_sector_relative_strength_pp`和`auction_sector_breadth`；通用风险字段必须更新至09:25。这些是未来触发条件，盘后不得预填。

## 运行

```bash
python3 ../../scripts/screen_sentiment_momentum.py input.csv --mode pre-close \
  --as-of 2026-09-03T14:00:00+08:00 --data-as-of 2026-09-03T14:00:00+08:00 \
  --source SOURCE --adjustment forward --benchmark 沪深主板 \
  --trading-day true --calendar-source EXCHANGE_CALENDAR
python3 ../../scripts/screen_sentiment_momentum.py --self-test
```

输出新增：`as_of`、`data_as_of`、`source`、`adjustment`、`benchmark`、`trading_day`、`calendar_source`、`signal_state`、`selection_role`、`selection_exclusion`、`quality_score`、`quality_total`、`passed_items`、`failed_items`、`core_failures`、`filter_reasons`、`veto_reasons`、`missing_fields`、`invalid_fields`、`fundamental_gate`、`trigger_route`、`target_scenario`、`execution_window`、`pre_trade_invalidation`、`position_limit`和`t1_plan`。同代码去重、同行业只保留更强一只，默认最多1只主候选和2只备选；其余保留为审计行并标记`not_selected`。
