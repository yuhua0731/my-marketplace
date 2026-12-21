# 尾盘选股数据契约

`../../scripts/screen_candidates.py`接收UTF-8 CSV。百分比字段使用百分点，例如`3.2`表示3.2%；占比字段使用0–1小数。价格必须采用同一复权口径。

## 基础轻筛字段

| 字段 | 含义 |
|---|---|
| `code`, `name` | 六位证券代码、简称 |
| `price` | 截止时点价格或收盘价，元 |
| `pct_change` | 当日涨跌幅，百分点 |
| `amount` | 当日成交额，元 |
| `turnover_rate` | 换手率，百分点 |
| `listed_days` | 上市交易日数 |
| `is_st`, `is_suspended`, `at_limit` | 布尔值，可用`true/false`、`1/0`、`yes/no` |
| `three_day_pct`, `five_day_pct` | 近3/5日累计涨幅，百分点 |

## 六项评分字段

| 字段 | 含义或公式 |
|---|---|
| `relative_strength_pp` | 个股涨幅减行业或基准涨幅，百分点 |
| `tail_above_vwap_ratio` | 14:30后价格在VWAP上方的采样占比 |
| `close_vwap_pct` | 截止价相对VWAP偏离，百分点 |
| `close_location` | `(截止价-日低)/(日高-日低)` |
| `upper_shadow_ratio` | `(日高-max(开盘,截止价))/(日高-日低)` |
| `tail_volume_ratio` | 尾30分钟量/过去20日同时间段中位数 |
| `tail_return_pct` | 14:30至截止时点收益，百分点 |
| `sector_breadth` | 行业上涨家数/可交易家数 |
| `sector_relative_strength_pp` | 行业涨幅减基准涨幅，百分点 |
| `ma5_distance_pct` | 截止价相对MA5偏离，百分点 |
| `auction_jump_pct` | 14:55至收盘集合竞价跳升，百分点；盘中未发生时留空 |
| `bad_notice` | 截止时点已核实重大不利公告或事件，布尔值 |

## 可选趋势与突破字段

`ma5`、`ma10`、`ma5_prev`、`ma10_prev`齐全，且`ma5 > ma10`、两者均高于前一交易日时，输出`ma_alignment_tag=bullish_alignment`；完整但不满足时为`mixed`，缺失则留空。该标签不改变六项得分。

| 字段 | 含义 |
|---|---|
| `prior_20d_high` | 不含信号日的此前20日最高价 |
| `signal_day_high` | 信号日最高价，供次日突破回踩确认 |
| `signal_volume_ratio_20d` | 信号日量/此前20日均量 |
| `breakout_state` | 可选预计算值：`fresh_breakout/weak_breakout/near_resistance/healthy_pullback/other` |

合法预计算值优先；否则脚本按价格、前高、量比和MA字段计算。结构标签和`candidate_tier`不改变六项得分。

## 底部状态合并字段

直接计算 D0 时需提供同一复权口径的 `open`（今开）与 `price`（14:30 截止价）。仅 `price > open` 算收阳，等于开盘价不通过。`pct_change` 仍用于基础轻筛。缺失或无效的今开返回 `needs_confirmation_data`，不以昨收代替。仅做六项评分、合并已预计算状态或复核 D1–D3 时无需额外填写今开。

可传入`../../scripts/scan_bottom_volume.py`生成的：

- `bottom_volume_state`, `bottom_volume_reasons`
- `bottom_signal_date`, `bottom_confirm_date`, `bottom_confirmation_age_days`
- `bottom_signal_low`, `bottom_signal_high`
- `projected_volume_ratio_5d`, `volume_1430_share_median_20d`
- `projected_volume`, `volume_ratio_5d`, `drawdown_from_20d_high_pct`

合并后`bottom_pool_status=review`表示已确认且通过轻筛；`observe`表示仍在确认窗口；`blocked`表示基础条件或否决项不合格；`inactive`表示失效、过期或拒绝。它与尾盘`screen_status`相互独立。

## 底部扫描日线字段

长表中每行是一只股票的一个交易日：

| 字段 | 含义 |
|---|---|
| `date`, `code`, `name` | 交易日、代码、简称 |
| `open`, `high`, `low`, `close` | 同一复权口径OHLC。D0 用截至14:30的高、低和截止价判定收阳（`close > open`），历史回放禁止使用之后的价格 |
| `volume` | 已完成交易日的全天成交量；当前日收盘前可暂填累计量，后续必须回补全天量 |
| `volume_1430` | 同一数据源的14:30累计成交量 |
| `turnover_rate_1430` | 14:30累计换手率，百分点 |

每只股票至少21个连续交易日。脚本以此前20日`volume_1430/volume`中位数反推D0预计全天量；历史回测不得读取D0的实际收盘量。代码和日期可乱序，脚本会排序。

## 推荐流程

1. 全市场快照生成基础字段并轻筛。
2. 全市场批量日线运行底部状态扫描，不逐只抓网页。
3. 只为轻筛通过或底部状态活跃者下载分时、行业数据。
4. 对`watch/reserve`及底部`confirmed`候选复核公告。

```bash
python3 ../../scripts/scan_bottom_volume.py daily.csv --output bottom.csv
python3 ../../scripts/screen_candidates.py candidates.csv \
  --bottom-signals bottom.csv --output ranked.csv
python3 ../../scripts/screen_candidates.py --self-test
```

默认关闭预算过滤。已确认单只试仓上限时，用`--max-lot-cost`传入金额（元）；传入`0`也表示关闭。供应商“主力净流入”口径不统一，不是必填字段或评分项。

预算过滤按Yu当前股票买入佣金万0.9免五估算；税费及其他费用以最新规则和券商交割单为准。
