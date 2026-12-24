#!/usr/bin/env python3
"""一键新建空白学习卡片，自动填入今天日期，不覆盖已有文件。

用法:
    python3 scripts/new.py case luckin-coffee
    python3 scripts/new.py ai rag
    python3 scripts/new.py interview didi-pm-01
    python3 scripts/new.py project my-ai-tool
"""

from datetime import date
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent

TARGETS = {
    "case": (ROOT / "templates" / "case-card.md", ROOT / "business-cases"),
    "ai": (ROOT / "templates" / "ai-card.md", ROOT / "ai-knowledge"),
    "interview": (ROOT / "templates" / "interview-card.md", ROOT / "interviews"),
}

PROJECT_TEMPLATE = """---
title: 项目名称
date: YYYY-MM-DD
tags: []
summary: 一句话说明这个项目解决什么问题
---

> 代码仓库链接：（独立 GitHub 仓库，建好后补充）

## 过程日志

### YYYY-MM-DD
- 
"""


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] not in ("case", "ai", "project", "interview"):
        print("用法: python3 scripts/new.py <case|ai|project|interview> <文件名>")
        print("示例: python3 scripts/new.py case luckin-coffee")
        print("      python3 scripts/new.py ai rag")
        print("      python3 scripts/new.py interview didi-pm-01")
        return 1

    kind, raw_name = sys.argv[1], sys.argv[2].strip()
    filename = raw_name if raw_name.endswith(".md") else f"{raw_name}.md"
    today = date.today().isoformat()

    if kind == "project":
        target_dir = ROOT / "projects"
        content = PROJECT_TEMPLATE.replace("YYYY-MM-DD", today)
    else:
        template_path, target_dir = TARGETS[kind]
        content = template_path.read_text(encoding="utf-8").replace("YYYY-MM-DD", today)

    target_dir.mkdir(parents=True, exist_ok=True)
    dest = target_dir / filename
    if dest.exists():
        print(f"⚠️ 文件已存在，未覆盖: {dest.relative_to(ROOT)}")
        return 1

    dest.write_text(content, encoding="utf-8")
    print(f"✅ 已创建空白卡片: {dest.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
