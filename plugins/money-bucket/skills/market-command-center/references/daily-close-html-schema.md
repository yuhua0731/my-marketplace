# 每日收盘HTML数据契约

渲染器接收UTF-8 JSON。百分比和金额均作为已格式化字符串传入，避免渲染器猜测单位。

## 顶层字段

```json
{
  "date": "2026-09-03",
  "generated_at": "2026-09-03 15:20 CST",
  "data_as_of": "2026-09-03 15:00 CST（收盘）",
  "title": "A股每日收盘总控",
  "headline": "存量轮动延续，电网设备尝试接力，农业进入退潮确认。",
  "regime": {"label": "震荡轮动", "tone": "warning", "confidence": "中"},
  "sentiment": {"label": "分歧", "tone": "warning", "confidence": "中"},
  "market_mode": {"label": "存量轮动", "tone": "warning", "confidence": "中"},
  "risk": {"label": "偏高", "tone": "negative", "confidence": "中"},
  "metrics": [],
  "sectors": [],
  "scenarios": [],
  "position": {},
  "risks": [],
  "data_gaps": [],
  "sources": []
}
```

`tone`只允许`positive`、`neutral`、`warning`、`negative`、`info`；未知值按`neutral`显示。

## 数组对象

### metrics

```json
{"label": "两市成交额", "value": "1.76万亿元", "delta": "较昨日-323亿元", "tone": "warning", "source": "交易所汇总"}
```

### sectors

```json
{
  "name": "电网设备",
  "stage": "接力候选",
  "tone": "positive",
  "strength": "5日相对沪深300 +3.1%",
  "breadth": "上涨占比64%",
  "leaders": "容量核心A；情绪核心B",
  "evidence": "宽度与成交同步改善",
  "counter": "首板数量尚未连续扩散",
  "trigger": "前30分钟核心承接且中位股扩散",
  "invalidation": "核心跌破前收且板块宽度低于40%"
}
```

### scenarios

```json
{"title": "主情景", "condition": "量能维持且接力板块扩散", "stance": "维持仓位，只做确认后的核心", "invalidation": "成交缩量且宽度转弱", "tone": "positive"}
```

### position

```json
{
  "stance": "降低最大风险仓位",
  "max_risk": "40%",
  "reason": "情绪退潮且成交无法扩张",
  "actions": ["停止追高", "只处理达到失效条件的仓位"]
}
```

`max_risk`无法从最新纪律或资产清单确认时填`无法确认`，不得猜测。

### sources

```json
{"label": "上交所市场数据", "url": "https://www.sse.com.cn/", "as_of": "2026-09-03"}
```

只保留直接支持正文的来源。URL仅允许`http`或`https`；其余会显示为纯文本。

## 完整性

- 必需：`date`、`generated_at`、`data_as_of`、`headline`以及四个状态对象。
- `metrics`应有4–8项，`sectors`默认6项但不设硬上限，`scenarios`不超过3项。
- 数组可为空，但必须在`data_gaps`解释原因。
- 缺字段时渲染器显示`—`；分析端不得因此伪造默认值。
