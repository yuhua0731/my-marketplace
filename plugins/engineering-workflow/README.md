# Engineering Workflow

团队研发流程的 Codex 插件。使用 [issue-create](skills/issue-create/SKILL.md) 按[工作项规范](standards/work-items.md)生成简短草稿，集中确认后再创建。

例如，“在 hc 的 Zephyr 里起草一个 Issue，排查相机重连后偶尔停止上报的问题”。优先指派给用户指定的人，其次根据分工和相关开发记录选择明确的负责人，无法判断时才指派给当前用户。

插件标识为 `engineering-workflow@my-marketplace`，由仓库根目录的 `.agents/plugins/marketplace.json` 统一注册。

## AI 安装与首次配置

可直接告诉 AI “帮我安装 engineering-workflow，检查 hc 的 Zephyr 项目能否访问。”

1. 确认已添加本仓库的插件市场。缺少插件时运行 `codex plugin add engineering-workflow@my-marketplace`，已有安装直接复用。
2. 按[访问指引](standards/devops-access.md)检查指定组织和项目。仅在缺少或需要调整凭据时，引导用户在本机配置个人 PAT。
3. 用户配置后重试只读检查，说明当前账号、项目访问结果和未验证的权限。只需离线起草时跳过授权。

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
