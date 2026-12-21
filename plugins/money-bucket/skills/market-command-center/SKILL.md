---
name: market-command-center
description: "Produce an A-share market command view that combines broad-market regime, sentiment cycle, liquidity mode, sector rotation, leading/relay/fading sectors, and a conditional position bias. Use for 大盘情绪、牛熊阶段、主升/接力/退潮板块、资金轮动、每日收盘总控或统一HTML收盘总结; do not use for single-stock diagnosis, stock screening, or automatic trading."
---

# 大盘情绪总控

把全市场信息压缩成一个当下状态和次日验证方案。结论是风险总开关，不替代个股买卖判断，也不自动下单。

开始前读取[证据规范](../../references/evidence-policy.md)、[市场数据契约](../../references/market-data-contract.md)、[通用输出契约](../../references/common-output-contract.md)、[总控判定口径](references/regime-and-sector-cycle.md)和[HTML数据契约](references/daily-close-html-schema.md)。涉及Yu的实盘仓位倾向时，再读取`/Users/huayu/Documents/Obsidian Vault/理财ObsidianVault/11-交易规则.md`与最新资产清单；个人纪律覆盖本技能默认值。

## 工作流

1. **固定时点**：核验A股交易日历。盘中与收盘数据不得混用；收盘总结使用15:00完整行情，并注明生成时间、复权、分类口径和来源。
2. **建立市场底盘**：比较主要宽基指数的趋势、全市场成交额与5/20日基准、上涨宽度、中位数涨幅、涨跌停、炸板率、新高/新低。单个指数点位或一次金叉不能单独定义牛熊。
3. **判定四个总状态**：依照总控判定口径，分别给出市场阶段、情绪周期、资金模式和风险温度；冲突证据必须保留，并降低置信度。
4. **扫描板块周期**：覆盖统一口径的一级行业与当日活跃概念。先做相对强度和宽度，再核验容量核心、趋势龙头、情绪梯队、接力率及公告催化；区分主升、接力候选、启动、修复、分歧、退潮，不靠一只高标代表整个板块。
5. **形成次日剧本**：最多输出一个主情景、一个弱化情景和一个反转情景。每个情景均包含触发、应对和失效条件，不给伪精确概率。
6. **给风险仓位倾向**：只给“允许小幅增加 / 维持 / 降低最大风险仓位 / 暂停新增风险”之一，并说明理由。具体股票仍转交相应诊股或选股技能。
7. **生成固定HTML**：内容先落为符合数据契约的JSON，再调用渲染器。不得临时改配色、栏目顺序或堆砌长段落。

## 调用现有技能

- 全市场量能、资金口径与轮动：遵循`market-rotation`。
- 指定板块的龙头、梯队与接力：遵循`sector-analysis`。
- 需要解释指数技术结构时：遵循`technical-stage`，但不强行套五浪。
- 个股诊断、尾盘或情绪动量候选不属于总控默认输出；只有用户明确要求时再分别调用。

## 结论纪律

- 市场阶段是当前标签，可以直接跳转，不是必须顺序经过的状态机。
- 成交不扩张且板块强弱明显跷跷板时，默认“存量轮动”；不因局部涨停潮判定全面牛市。
- 主升必须同时有板块相对强度、宽度、量价和梯队证据；只有龙头上涨时标为抱团或局部分歧。
- “主力净流入”仅为供应商算法标签，不能证明机构身份、成本或意图。
- 数据缺失时显示“数据不足”，不得用前一日数字、传闻或截图补齐。
- 不把宏观愿望、整数关口或外围单一事件写成确定性结论。

## HTML输出

将当天JSON保存到临时文件后运行：

```bash
python3 scripts/render_daily_close.py input.json output.html
```

默认文件名为`YYYY-MM-DD.html`。固定版面顺序为：一句话结论 → 四个总状态 → 核心市场数据 → 板块阶段 → 次日情景 → Yu仓位倾向 → 风险/缺口/来源。

正文限制：

- 一句话结论不超过45个汉字。
- 核心数据4–8项；板块默认6个，可按行情或用户要求扩展，其中重点最多3个；次日情景最多3个。
- 每个证据、触发和失效字段各不超过60个汉字。
- 事实、计算和推断分开；没有可靠来源的字段写“无法确认”。
- HTML必须自包含、无外链脚本、无横向滚动，并保留数据时点及来源链接。

若用户只问即时总控，可先给同结构的精简文本；明确要求每日收盘总结时必须生成HTML文件。
