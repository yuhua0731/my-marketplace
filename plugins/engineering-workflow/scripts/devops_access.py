"""Read-only Azure DevOps identity and optional Boards access check."""

import argparse
import base64
import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

PAT_NAMES = {"hcrobots": "AZURE_DEVOPS_HC_PAT", "SimplAutomation": "AZURE_DEVOPS_SIMPL_PAT"}


class AccessError(Exception):
    """A user-facing diagnostic without authentication headers or server responses."""


def _get(org, path, action):
    name = PAT_NAMES[org]
    token = os.environ.get(name)
    if not token:
        raise AccessError(
            f"未检测到 {name}。请在 https://dev.azure.com/{org}/_usersSettings/tokens "
            "配置个人 PAT，仅保存在本机，不要发到聊天里。"
        )
    request = Request(f"https://dev.azure.com/{org}/{path}", headers={"Accept": "application/json"})
    auth = base64.b64encode(f":{token}".encode()).decode()
    request.add_unredirected_header("Authorization", "Basic " + auth)
    try:
        with urlopen(request, timeout=10) as response:
            return json.load(response)
    except HTTPError as exc:
        hint = {
            401: f"请核对 {name} 的组织、有效期和权限范围",
            403: "请核对账号权限和组织策略",
            404: "请核对组织、项目名和访问权限",
        }.get(exc.code, "请检查 Azure DevOps 服务状态")
        raise AccessError(f"{org} {action}返回 HTTP {exc.code}，{hint}") from exc
    except (URLError, TimeoutError) as exc:
        raise AccessError(f"无法连接 {org}，请先检查网络") from exc
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise AccessError(f"{org} {action}未返回 JSON，请检查登录状态和网络") from exc


def current_user(org):
    data = _get(org, "_apis/connectionData?api-version=7.1-preview.1", "身份查询")
    try:
        user = data["authenticatedUser"]
        account = user["properties"]["Account"]["$value"]
        active = user["isActive"]
    except (KeyError, TypeError) as exc:
        raise AccessError(f"{org} 身份响应异常，无法确认当前用户") from exc
    if active is not True or not isinstance(account, str) or not account.strip():
        raise AccessError(f"无法确认 {org} 的当前用户")
    return account


def main():
    parser = argparse.ArgumentParser(description="只读验证当前用户，指定项目时同时检查 Boards 读取权限。")
    parser.add_argument("org", choices=PAT_NAMES)
    parser.add_argument("--project", help="Azure DevOps 项目名")
    args = parser.parse_args()
    try:
        print(f"{args.org} 当前用户 {current_user(args.org)}", flush=True)
        if args.project is not None:
            if not args.project.strip() or args.project in (".", ".."):
                parser.error("请提供有效的项目名")
            path = f"{quote(args.project, safe='')}/_apis/wit/workitemtypes?api-version=7.1"
            result = _get(args.org, path, f"{args.project} 工作项类型查询")
            if not isinstance(result, dict) or not isinstance(result.get("value"), list):
                raise AccessError("未获得有效的工作项类型列表，读取权限未确认")
            print(f"{args.project} 工作项类型可读，未验证写入权限")
    except AccessError as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    main()
