# Huayu Marketplace

Personal Claude Code and Codex plugin marketplace.

## Claude Code

```bash
/plugin marketplace add yuhua0731/my-marketplace
```

## Plugins

### embedded-design-docs
HLD, LLD, and unified design documents for embedded software.

```bash
/plugin install embedded-design-docs@my-marketplace
```

### coworkers
Virtual coworker personas for design review and technical decisions.

```bash
/plugin install coworkers@my-marketplace
```

### codex-review-council
Adds GitHub Copilot CLI with a Claude model as a second local code reviewer when explicitly requested.

```bash
/plugin install codex-review-council@my-marketplace
```

### money-bucket
Yu 的 A 股与 ETF 分析插件，包含大盘情绪总控、诊股、阶段、尾盘/形态/情绪动量选股、板块轮动、ETF 波段系数和统一 HTML 收盘总结。

[交易员](plugins/money-bucket/skills/trader)分类提供 7 项技能，覆盖交易想法、技术分析、新闻解读、策略回测、组合风控、交易日志和每日交易计划。仅辅助决策，不自动下单。

```bash
codex plugin add money-bucket@my-marketplace
```

### [engineering-workflow](plugins/engineering-workflow/README.md)
通过 `issue-create` 起草、拆分和创建 Azure DevOps 工作项，集中确认后再写入。

```bash
codex plugin add engineering-workflow@my-marketplace
```

## Codex

Native Codex marketplace metadata lives at `.agents/plugins/marketplace.json`.
Plugin payloads live directly under `plugins/<plugin-name>/`.
