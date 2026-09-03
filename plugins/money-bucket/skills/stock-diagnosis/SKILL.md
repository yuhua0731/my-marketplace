---
name: stock-diagnosis
description: Diagnose one named A-share stock across current trend, price/volume, relative strength, disclosed fundamentals, valuation, announcements, and source-labelled chip or order-flow proxies. Use for 诊股、持仓复核、为什么涨跌 or a comprehensive single-stock review; do not use for universe screening, a pure technical-stage question, sector-wide leadership, or ETF coefficient plans.
---

# 个股诊断

给一只A股做可核验的多维诊断。先给结论，再区分事实、模型结果和推断；不把指标写成确定性买卖指令。

开始前读取[证据规范](../../references/evidence-policy.md)、[市场数据契约](../../references/market-data-contract.md)和[通用输出契约](../../references/common-output-contract.md)；涉及实盘动作时再读取[A股与ETF执行约束](../../references/a-share-market-rules.md)。

## 建立口径

- 确认证券代码、市场、分析时点和主要持有周期；同名或代码不清时先核实。
- 需要仓位建议时读取用户给出的成本、数量、计划周期和风险上限；缺失时只给条件，不猜持仓。
- 实时或“今天”的问题必须获取当日行情并注明时点。公告与财务事实优先交易所和公司披露，行情及资金字段注明提供商。
- 日线比较使用同一复权口径；不要从一张分时截图外推完整成交、筹码或公告情况。

## 诊断流程

1. **市场结构**：检查高低点、MA5/10/20/60方向、ATR、成交量、换手和关键缺口，给出上升、震荡、转弱或下降结论及反证。
2. **量价与相对强度**：比较个股、所属行业和合适宽基的1/5/20日表现与成交变化，区分个股相对强势、板块共振或跟涨；相对强弱不证明因果上的“独立走势”。
3. **筹码与订单流**：按[筹码、订单流与估值口径](references/flow-and-valuation.md)解释数据。只报告来源可识别的估算或大单分类，不据此断言机构、庄家或单一主力行为。
4. **基本面**：用最近年报和最新一期报告检查收入、归母与扣非利润、毛利率、经营现金流、负债、资本开支、股本稀释和一次性项目；周期公司同时检查产品价格与产能阶段。
5. **估值**：选择适合行业和盈利阶段的方法，与自身历史及可比公司交叉检查。给保守、基准、乐观区间、关键假设和失效条件，不给伪精确“真实价值”。
6. **消息与风险**：核验近期公告、监管、减持、解禁、业绩预告、行业政策和可验证催化；传闻单列为未证实，不得代替事实。
7. **合并判断**：列出看多证据、看空证据、尚缺数据、观察触发和失效条件。需要行动建议时使用“观察／持有／条件式减增仓”，同时核对A股T+1、可卖数量和费用；不自动下单。

## 输出

依次提供：

1. 一句话结论与数据时点。
2. `趋势与量价 / 板块相对强度 / 筹码与订单流 / 基本面 / 估值 / 消息风险` 六项表格，每项写证据、结论、可信度或数据缺口。
3. 保守、基准、乐观情景及各自触发条件。
4. 最近支撑压力只作摘要；用户要求详细阶段、五浪或完整支撑压力时，改用 `technical-stage` 联合分析。

禁止“必涨”“主力已经吸筹”“洗盘结束”等无法由公开数据证明的表述。
