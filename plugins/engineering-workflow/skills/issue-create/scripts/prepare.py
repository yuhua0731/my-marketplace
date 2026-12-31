"""Validate one work item draft from stdin and resolve its default assignee. No writes."""

import json
import math
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from devops_access import AccessError, current_user

ORGS = {"hcrobots": "Epic", "SimplAutomation": "Initiative"}
KINDS = {"feature", "bug", "optimization", "refactor", "research",
         "investigation", "docs", "test", "maintenance", "support"}
SOURCES = {"field", "customer", "product", "test-team", "internal"}


def validate(item):
    errors = []
    if not isinstance(item, dict):
        return ["输入应为单个工作项 JSON 对象"]
    fields = {"org", "project", "type", "title", "tags", "priority", "days", "parent_id", "assigned_to"}
    for key in sorted(item.keys() - fields):
        errors.append(f"未知字段 {key}，请检查字段名")
    for key in ("org", "project", "type", "title", "assigned_to"):
        if key == "assigned_to" and key not in item:
            continue
        value = item.get(key)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{key}={value!r}，应为非空字符串")
    org, kind = item.get("org"), item.get("type")
    if isinstance(org, str) and org:
        if org not in ORGS:
            errors.append(f"org={org!r}，仅支持 hcrobots、SimplAutomation")
        elif kind not in (ORGS[org], "Issue", "Task"):
            errors.append(f"type={kind!r}，{org} 使用 {ORGS[org]}、Issue 或 Task")
    title = item.get("title")
    if isinstance(title, str) and not re.fullmatch(r"\[[^\]\r\n]*[^\s\]]\] +\S[^\r\n]*", title):
        errors.append(f"title={title!r}，应为 [产品或模块] 具体工作内容")
    priority = item.get("priority")
    if type(priority) is not int or priority not in range(1, 5):
        errors.append(f"priority={priority!r}，应为 1 到 4 的整数")
    parent = item.get("parent_id")
    if kind == "Task" or "parent_id" in item:
        if type(parent) is not int or parent <= 0:
            errors.append(f"parent_id={parent!r}，应为父项的正整数 ID，Task 须关联 Issue")
    if "days" in item:
        days = item["days"]
        if kind in ("Initiative", "Epic"):
            errors.append(f"{kind} 不直接填写 days")
        elif type(days) not in (int, float) or not math.isfinite(days) or days <= 0 or days % 0.5:
            errors.append(f"days={days!r}，应为 0.5 人天的正整数倍")
    tags = item.get("tags", [])
    if not isinstance(tags, list) or any(not isinstance(t, str) or not t.strip() for t in tags):
        errors.append(f"tags={tags!r}，应为非空字符串组成的数组")
    else:
        kinds = [t for t in tags if t in KINDS]
        if len(kinds) > 1 or (kind == "Issue" and not kinds):
            errors.append(f"工作性质={kinds!r}，至多一个，Issue 必须恰好一个")
        sources = [t for t in tags if t in SOURCES]
        if len(sources) > 1:
            errors.append(f"工作来源={sources!r}，至多一个")
        for tag in tags:
            if tag.startswith("target-"):
                errors.append(f"标签 {tag!r} 请改成自然语言的预计版本说明")
    return errors


def main():
    try:
        item = json.load(sys.stdin)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"JSON 格式错误，{exc}") from exc
    errors = validate(item)
    if errors:
        raise SystemExit("\n".join(errors))
    if "assigned_to" not in item:
        try:
            item["assigned_to"] = current_user(item["org"])
        except AccessError as exc:
            raise SystemExit(str(exc)) from exc
    print(json.dumps(item, ensure_ascii=False))


if __name__ == "__main__":
    main()
