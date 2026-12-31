"""在临时 Codex 环境中检查插件结构和本地安装。"""

import json
import os
from pathlib import Path
import subprocess
import tempfile


PACKAGE = Path(__file__).resolve().parents[1]
ROOT = PACKAGE.parents[1]
MARKET = "my-marketplace"


def check():
    # Codex CLI 可能把损坏的清单当作 local 版本安装。
    manifest = PACKAGE / ".codex-plugin" / "plugin.json"
    try:
        metadata = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise SystemExit(f"无法读取 {manifest}，{error}") from error
    if not isinstance(metadata, dict) or metadata.get("name") != PACKAGE.name:
        raise SystemExit(f"{manifest} 的 name 应为 {PACKAGE.name}")
    version = metadata.get("version")
    if not isinstance(version, str) or not version.strip():
        raise SystemExit(f"{manifest} 缺少有效的 version")

    for name in ("skills", "standards", "scripts"):
        if not (PACKAGE / name).is_dir():
            raise SystemExit(f"缺少插件目录 {PACKAGE / name}")

    skills = [
        p for p in (PACKAGE / "skills").iterdir()
        if p.is_dir() and not p.name.startswith(".")
    ]
    for skill in sorted(skills):
        if not (skill / "SKILL.md").is_file():
            raise SystemExit(f"缺少 Skill 入口 {skill / 'SKILL.md'}")

    with tempfile.TemporaryDirectory(prefix="engineering-workflow-") as home:
        def codex(*args):
            output = subprocess.check_output(
                ["codex", "plugin", *args, "--json"],
                cwd=home,
                env={**os.environ, "CODEX_HOME": home},
                text=True,
            )
            return json.loads(output)

        catalog = codex("marketplace", "add", str(ROOT))
        if catalog["marketplaceName"] != MARKET:
            raise SystemExit(f"插件目录名称为 {catalog['marketplaceName']}，期望 {MARKET}")

        plugin_id = f"{PACKAGE.name}@{MARKET}"
        codex("add", plugin_id)
        installed = codex("list", "--marketplace", MARKET)["installed"]
        plugin = next((p for p in installed if p["pluginId"] == plugin_id), None)
        if not plugin or not plugin["enabled"] or Path(plugin["source"]["path"]).resolve() != PACKAGE:
            raise SystemExit(f"未能从 {PACKAGE} 加载并启用 {plugin_id}")
        if plugin["version"] != version:
            raise SystemExit(f"安装版本为 {plugin['version']}，清单版本为 {version}")
        print(f"隔离安装通过  {plugin_id}  v{version}  Skill 入口数 {len(skills)}")


if __name__ == "__main__":
    check()
