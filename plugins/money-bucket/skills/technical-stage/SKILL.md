---
name: technical-stage
description: Assess the technical phase of one named stock or ETF over a stated horizon using swing structure, moving averages, volume, support/resistance zones, and conditional Elliott-wave scenarios. Use for 上升或下降阶段、几浪、顶底、支撑压力; do not use for fundamentals, comprehensive diagnosis, or universe screening.
---

# 阶段走势分析

识别当前技术状态、候选支撑压力和状态切换条件。阶段是当下信号，不是必须依次经过的状态机；价格可跳过某一标签。

开始前读取[证据规范](../../references/evidence-policy.md)、[市场数据契约](../../references/market-data-contract.md)和[通用输出契约](../../references/common-output-contract.md)；涉及实盘动作时再读取[A股与ETF执行约束](../../references/a-share-market-rules.md)。

## 数据与周期

- 确认证券、分析时点和用户关注周期。未指定时，以日线判断未来2–8周，并用周线校验大结构。
- 使用同一复权口径的OHLCV；日线至少120个交易日。盘中结论同时注明未完成K线，不能冒充收盘确认。
- 指定周期的结论不得由更短周期单独推翻；30分钟转强可先于日线，但应标为预启动而非日线反转。

## 判断步骤

1. 按[阶段与价位方法](references/stage-and-level-method.md)识别最近有效摆动高低点。
2. 结合高低点序列、MA5/10/20/60方向、价格相对均线、成交量和ATR，把当前状态标为：筑底候选、突破测试、上升趋势、上升中整理、震荡区间、顶部风险、下降趋势或修复反弹。
3. 分别从20/60/120日拐点、成交密集区、缺口、前期平台和均线共振寻找价位；相近价位合并成区域，不输出唯一“顶”或“底”。
4. 给最近支撑、深层支撑、最近压力和突破后压力，并为每一区域列触碰次数、周期共振与失效条件。
5. 只有用户询问五浪或结构明显时才做艾略特波浪计数；必须给主计数、至少一个备选计数、锚点和失效价，不写成确定事实。
6. 把下一步写成条件：放量突破并收盘确认、回踩守住、跌破后次日收不回等。不得因盘中一次触碰直接宣布突破或见底。

## 输出

先给一句状态结论，再输出：

| 当前阶段 | 结构证据 | 最近支撑 | 深层支撑 | 最近压力 | 转强触发 | 转弱/失效 |
|---|---|---|---|---|---|---|

如做波浪分析，另列：

| 方案 | 浪形锚点 | 当前可能位置 | 成立条件 | 失效条件 |
|---|---|---|---|---|

结尾明确数据时点、复权口径、未完成K线和仍有歧义的结构。不要用“必到目标价”“精准抄底”或“已经确认第五浪”等表述。
