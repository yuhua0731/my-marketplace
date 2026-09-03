---
name: sector-analysis
description: Analyze one named A-share sector using breadth, relative strength, core leaders, sentiment leaders, limit-up ladders, board-open rates, continuation, valuation dispersion, and verified catalysts. Use for 板块龙头、情绪票、连板梯度或接力强弱; do not use for whole-market rotation ranking or a comprehensive diagnosis of one stock.
---

# 板块分析

判断一个指定板块的整体强度、内部梯队和接力质量。核心龙头与情绪龙头必须分开，涨停本身不等于行业龙头。

开始前读取[证据规范](../../references/evidence-policy.md)、[市场数据契约](../../references/market-data-contract.md)和[通用输出契约](../../references/common-output-contract.md)；涉及实盘动作时再读取[执行约束](../../references/a-share-market-rules.md)。

## 先固定范围

- 说明板块分类提供商、成分股集合和数据时点；同名概念口径不同时不得混算。
- 剔除停牌股；ST、上市不足60日、不同涨跌幅制度和一字板单独标记，避免扭曲宽度及接力率。
- 盘中分析注明涨停和炸板状态仍可能变化；收盘后才形成当日最终梯度。

## 分析流程

1. **板块强度**：计算板块相对合适宽基的当日、5日和20日表现，以及成交额相对20日中位数、上涨家数占比、中位数涨幅、新高/新低数和涨跌停数。
2. **龙头分层**：按[龙头与接力口径](references/leader-and-ladder-method.md)分别识别基本面/容量核心、趋势龙头和情绪龙头；每一类均列证据和反证，不凭简称或单日涨幅指定龙头。
3. **情绪梯队**：列首板、2板、3板及以上，记录封板时间、开板次数、成交额、换手和是否一字不可交易；计算封板率、炸板率和前一日梯队的晋级率，明确分母。
4. **接力质量**：检查高标是否继续晋级、中位股是否断层、首板数量是否扩散、板块中位数和核心趋势股是否同步。只有高标上涨而多数成分下跌时，标为局部情绪而非板块共振。
5. **催化与基本面**：核验公司公告、行业政策、产品价格或业绩事实；传闻单列。估值只看板块分布和拥挤风险，个股完整估值转交`stock-diagnosis`。
6. **当前状态**：在启动、扩散、高潮风险、分歧、退潮、修复中选择最符合证据的标签；这些是当前状态，可以跳转，不是强制顺序。
7. **次日观察**：给出继续增强、分歧转弱和修复成立的条件，不预测板块必然接力，不自动下单。

## 输出

- 结论：板块状态、相对强度和数据时点。
- 板块仪表：收益、量能、宽度、中位数、涨跌停、炸板率、晋级率。
- 龙头表：`类型 / 代码名称 / 证据 / 风险 / 次日确认 / 失效`。
- 连板梯度：逐层列股票及可交易性，指出梯队是否断层。
- 已核实催化、未证实信息、数据缺口和条件化次日情景。

禁止“主力统一行动”“板块明天必回流”“龙头一定晋级”等表述。
