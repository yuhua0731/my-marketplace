# Engineering Workflow

团队研发流程的 Codex 插件。当前版本只提供插件骨架和开发工具，尚未导入团队规范，也没有可调用的业务 Skill。

插件标识为 `engineering-workflow@my-marketplace`，由仓库根目录的 `.agents/plugins/marketplace.json` 统一注册。

## 三个环节

| 环节 | 负责什么 | 交给下一步的内容 |
| --- | --- | --- |
| 脚本校验 | 按已明确的规则检查输入和格式 | 实际值、预期值、问题位置及未执行的检查 |
| AI 审查 | 结合规范和原始材料，检查内容是否准确、完整 | 草稿、证据、缺失信息和需要判断的风险 |
| 人工确认 | 判断方案、风险和对外操作是否可接受 | 对具体对象、内容和操作的决定 |

例如，脚本可以核对构建对应的提交，AI 可以发现测试开始时间早于该提交，负责人决定是否需要补测。

## 文件放在哪里

| 路径 | 用途 |
| --- | --- |
| [插件清单](.codex-plugin/plugin.json) | 插件标识、版本和展示信息 |
| [standards/](standards/) | 团队规范原文，供不同 Skill 共同引用 |
| [skills/](skills/) | 每个流程一个子目录，入口为 `SKILL.md` |
| [scripts/](scripts/) | 多个流程共用的校验脚本 |
| [Skill 模板](templates/SKILL.md.template) | 新建流程时复制，模板本身不参与加载 |
| [开发检查脚本](scripts/check.py) | 检查目录结构，并在临时环境中验证安装 |

## 接入一个流程

1. 将适用的规范放入 `standards/`。同一条规则只维护一份原文。
2. 在 `skills/<skill-name>/` 下用模板创建 `SKILL.md`。写清触发场景，按相对路径引用适用的规范章节。只供该流程使用的脚本可以放在该 Skill 的 `scripts/`，输出模板放在 `assets/`。
3. 准备一份符合规范的输入和一份有明确错误的输入，验证输出和需要人工判断的部分。缺少证据时，保留待确认项。
4. 在 `my-marketplace` 仓库根目录执行 `python3 plugins/engineering-workflow/scripts/check.py`。检查使用本机的 Codex CLI 和临时 `CODEX_HOME`，完成后自动清理。通过仅表示插件包可安装，具体流程需要另行验证。

插件的运行时文件都放在本插件目录内，避免安装后依赖开发机上的路径。打包方式参考 [OpenAI 插件文档](https://developers.openai.com/plugins/build/plugins)。
