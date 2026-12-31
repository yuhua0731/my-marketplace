# Azure DevOps 访问指引

AI 协助安装、首次在线使用或访问失败时，先检查所需组织的身份。已有凭据可用就继续，不重复询问。只写草稿可以离线完成。

| 组织 | 个人令牌入口 | 本机环境变量 |
| --- | --- | --- |
| hc | [hcrobots](https://dev.azure.com/hcrobots/_usersSettings/tokens) | `AZURE_DEVOPS_HC_PAT` |
| simpl | [SimplAutomation](https://dev.azure.com/SimplAutomation/_usersSettings/tokens) | `AZURE_DEVOPS_SIMPL_PAT` |

## 只读检查

在插件目录执行对应命令。示例项目为 Zephyr，实际使用时替换为目标项目。省略 `--project` 只查身份。未指定组织时结合仓库远端判断，仍不明确才询问。

```bash
python3 scripts/devops_access.py hcrobots --project Zephyr
python3 scripts/devops_access.py SimplAutomation --project Zephyr
```

只检查选定的组织。能识别账号但无法读取 Boards 时，优先核对该项目权限及已有令牌的 Work Items 范围。用户本机配置完成后复用同一命令验证，不创建测试工作项。

## 给用户的提示

只展示本次需要的组织、链接、变量和权限，一次说清。以 hc 创建工作项为例：

> 当前环境未检测到 hcrobots 的个人 PAT。请用本人账号打开[个人访问令牌](https://dev.azure.com/hcrobots/_usersSettings/tokens)，选择 **New Token**，限定组织为 **hcrobots**，设置较短有效期，在 **Custom defined** 中选择 **Work Items → Read & write**。把令牌保存在本机的凭据管理器中，并通过 `AZURE_DEVOPS_HC_PAT` 提供给运行 Codex 的进程。配置后告诉我“已配置”即可，请勿把令牌发到聊天里。

需要具体操作时，根据实际系统和 Codex 启动方式补充。仅在终端临时使用时，可由用户在本机 Bash 或 zsh 执行 `read -rs AZURE_DEVOPS_HC_PAT && export AZURE_DEVOPS_HC_PAT`，粘贴令牌后按回车，再从该终端启动 Codex CLI。Simpl 换用对应变量。已打开的桌面应用不会继承这个终端的新变量。

## 判断与恢复

- 只读工作项申请 **Work Items → Read**，创建或修改才需要 **Read & write**。其他操作仅申请对应范围。不要求 Full access，不混用组织的凭据。
- 变量缺失时先检查当前进程能否读到变量。401 时核对组织、有效期和所需权限。403 时优先检查账号的项目权限及组织策略。网络错误或超时先排查连接。
- 不索取、打印或记录令牌，不将其放进命令参数、项目文件或工作项。不要因访问失败而改派负责人。
- 配置完成后只读验证身份及目标资源，再继续原任务。能识别账号不代表拥有写权限。配置完成不等于确认创建，写入结果不明时先查重。

参考 [微软个人访问令牌指南](https://learn.microsoft.com/azure/devops/organizations/accounts/use-personal-access-tokens-to-authenticate?view=azure-devops)。
