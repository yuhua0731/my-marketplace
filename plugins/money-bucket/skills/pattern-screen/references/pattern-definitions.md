# 形态数学口径

## 公共记号

- 下标`t`为截止交易日，所有OHLCV采用同一前复权口径。
- `SMA_n(x)`为最近n日算术平均；`VOLMA_n=SMA_n(volume)`。
- `TR=max(high-low, abs(high-prev_close), abs(low-prev_close))`，`ATR14=SMA_14(TR)`。
- `close_location=(close-low)/(high-low)`；振幅为0时该日不能用于需收盘位置的形态。
- 确认摆动低点：某日最低价严格低于左右各2根K线最低价；摆动高点相反。截止日右侧不足2根时，只能是未确认候选。
- 除三金叉外，价格失效缓冲统一为`max(价格×1%, 0.5×ATR14)`。

默认参数可由用户在扫描前覆盖；一旦开始历史回测或同批比较，不得根据结果中途调参。

## 三金叉

使用常见参数：

- 均线：`MA5=SMA_5(close)`、`MA10=SMA_10(close)`。
- MACD：EMA12、EMA26，`DIF=EMA12-EMA26`，`DEA=EMA_9(DIF)`。
- KDJ：9日RSV，K和D各采用3期平滑；数据源若平滑初值不同，需披露实现。

对任一快慢线，金叉事件是：

```text
cross_up(t) = fast(t) > slow(t) and fast(t-1) <= slow(t-1)
```

三项事件日期的最大值与最小值相差不超过2个交易日，且截止日`MA5>MA10`、`DIF>DEA`、`K>D`，才是`formed`。

`pending`要求窗口内已有1–2项事件；未交叉项连续两日满足`fast-slow`上升，且：

```text
normalized_gap = (slow-fast) / max(P90(diff_20)-P10(diff_20), epsilon) <= 0.10
```

其中`diff_20`是该组`fast-slow`近20日序列。已完成项反向交叉，或首项后三个交易日仍未完成，转`invalid`。

## 底部三倍放量

默认截止时点为14:30。对候选D0，用不包含D0的历史窗口：

```text
completion_fraction = median(volume_1430 / volume_full_day, D-20 ... D-1)
projected_volume_D0 = volume_1430_D0 / completion_fraction
projected_turnover_D0 = turnover_1430_D0 / completion_fraction
drawdown = 1 - close_D0 / max(high_D-20 ... high_D-1)
volume_ratio = projected_volume_D0 / mean(volume_D-5 ... volume_D-1)
close_location = (close_D0-low_D0)/(high_D0-low_D0)
upper_shadow_ratio = (high_D0-max(open_D0,close_D0))/(high_D0-low_D0)
```

20个参考日必须同时具备同口径的14:30累计量和全天量，且只能使用D0以前的数据。少于20个有效参考日时不产生信号。D0需满足`drawdown>=0.15`、`2.5<=volume_ratio<=3.5`、`1<=projected_turnover_D0<=12`、`close>open`、`close_location>=0.75`、`upper_shadow_ratio<=0.25`。

- `signal`：14:30盘中预测条件全部满足；只表示D0候选，不表示形态确认。
- `formed`：D1–D3未跌破D0低点，且先出现`volume_Di/actual_volume_D0<=0.75`，随后或同日`close_Dj>D0 high`。确认阶段使用收盘后已知的D0实际全天量，不继续使用预测量。
- `pending`：D0成立，当前仍在D0–D3且未形成或失效。
- `invalid`：D1–D3任一`low<D0 low`，或过D3未形成。

初始D0不合格是`none/rejected`，不是待确认。

## W底

在最近60日确认摆动低点中选择L1、L2：

```text
5 <= trading_days(L2-L1) <= 30
abs(L2-L1)/mean(L1,L2) <= max(0.03, ATR14/mean(L1,L2))
H = max(high between L1 and L2)
(H-mean(L1,L2))/mean(L1,L2) >= 0.05
```

底部量能用各低点前后各2日均量，要求`volume_L2_window <= 0.8 × volume_L1_window`。

- `pending`：L2右侧已有2根K线确认，价格未失效但尚未突破H。
- `formed`：`close > H×1.005`且`volume >= 1.2×VOLMA20`。
- `invalid`：`close < min(L1,L2)-buffer`，或L2后20个交易日仍未形成。

突破后的理论量度涨幅可记录为`H+(H-mean(L1,L2))`，只能作为压力参考，不能称目标必达价。

## 二浪反转阳

该名称使用以下规则化代理，不证明艾略特浪编号唯一：

1. A、B均为确认摆动点，`(B-A)/A>=0.10`，且B突破A之前20日最高价。
2. C为B后2–15日内确认摆动低点。
3. `retracement=(B-C)/(B-A)`，要求`0.382<=retracement<=0.786`且`C>A`。
4. B→C平均成交量不超过A→B平均成交量的85%。

结构成立但没有触发阳线时为`pending`。触发日R需同时满足：

```text
close_R > open_R
close_R-open_R >= 0.6×ATR14
close_location_R >= 0.75
close_R > high_R-1
volume_R >= 1.2×VOLMA5
close_R > MA5_R
```

全部满足是`formed`。C收盘跌破A、回撤超过0.786，或B后15日未触发则`invalid`。输出须附替代浪型可能及失效点。

## 上升通道

默认窗口40日。在窗口内分别提取确认摆动低点集合`(t_i, low_i)`和高点集合`(t_j, high_j)`，分别做OLS：

```text
lower(t)=a_L+b_L×t
upper(t)=a_H+b_H×t
slope_gap=abs(b_H-b_L)/max(abs(b_H),abs(b_L),epsilon)
```

`formed`要求：

- 高低点各至少2个；`b_L>0`且`b_H>0`。
- `slope_gap<=0.30`，两条回归的`R²>=0.50`。
- 至少两个低点距`lower(t)`不超过0.5个ATR14，至少两个高点距`upper(t)`不超过0.5个ATR14。
- `upper(t)>lower(t)`且窗口内没有收盘跌破下轨超过`buffer`。

若低点侧已满足至少2点、正斜率和`R²>=0.50`，但高点不足或平行条件未完成，为`pending`。`b_L<=0`或`close_t<lower(t)-buffer`时为`invalid`。

价格靠近上轨只能标记潜在压力，靠近下轨只能标记候选支撑；两者都不自动触发买卖。
