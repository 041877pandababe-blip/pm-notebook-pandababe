#!/usr/bin/env python3
"""扫描卡片顶部的 YAML frontmatter，自动生成 INDEX.md，并输出字段与标签体检提示。

仅使用 Python 标准库，无需安装第三方依赖。
用法:
    python3 scripts/build_index.py
"""

from collections import defaultdict
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
README_PATH = ROOT / "README.md"
INDEX_PATH = ROOT / "INDEX.md"

MODULES = [
    ("business-cases", "商业案例"),
    ("ai-knowledge", "AI 知识积累"),
    ("projects", "AI 项目过程日志"),
    ("interviews", "面经"),
]

COMPANY_GROUP_PREFIX = "面经 · 厂牌"

PLACEHOLDERS = {
    "品牌名",
    "概念或文章标题",
    "项目名称",
    "面经标题",
    "YYYY-MM-DD",
    "一句话结论（我的判断，不是文章观点）",
    "一句话结论（我自己的提炼，不是百科定义）",
    "一句话说明这个项目解决什么问题",
}


def load_tag_vocab() -> tuple[list[tuple[str, list[str]]], set[str], list[str], set[str]]:
    """从 README.md 的 TAG_VOCAB 区块解析标签分组、标签词表与面经厂牌词表。"""
    groups: list[tuple[str, list[str]]] = []
    known: set[str] = set()
    company_order: list[str] = []
    known_companies: set[str] = set()
    if not README_PATH.exists():
        return groups, known, company_order, known_companies

    text = README_PATH.read_text(encoding="utf-8")
    m = re.search(
        r"<!--\s*TAG_VOCAB_START\s*-->(.*?)<!--\s*TAG_VOCAB_END\s*-->",
        text,
        re.DOTALL,
    )
    if not m:
        return groups, known, company_order, known_companies

    for line in m.group(1).splitlines():
        line = line.strip()
        if not line.startswith("|") or line.startswith("|---") or "| 分类 |" in line:
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        if len(cols) < 2:
            continue
        group_name, tags_cell = cols[0], cols[1]
        tags = re.findall(r"`([^`]+)`", tags_cell)
        if tags:
            groups.append((group_name, tags))
            known.update(tags)
            if group_name.startswith(COMPANY_GROUP_PREFIX):
                for t in tags:
                    if t not in known_companies:
                        company_order.append(t)
                        known_companies.add(t)
    return groups, known, company_order, known_companies


def strip_quotes(val: str) -> str:
    val = val.strip()
    if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
        return val[1:-1].strip()
    return val


def parse_tags(raw: str) -> list[str]:
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        raw = raw[1:-1]
    if not raw.strip():
        return []
    parts = re.split(r"[,，]", raw)
    return [strip_quotes(p) for p in parts if strip_quotes(p)]


def parse_frontmatter(path: Path) -> tuple[dict, bool]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", text, re.DOTALL)
    if not m:
        return {}, False

    data: dict = {"title": "", "date": "", "company": "", "tags": [], "summary": ""}
    lines = m.group(1).splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if ":" not in line:
            i += 1
            continue
        key, val = line.split(":", 1)
        key = key.strip().lower()
        val = val.strip()
        if key == "tags":
            if val:
                data["tags"] = parse_tags(val)
            else:
                tags: list[str] = []
                while i + 1 < len(lines) and lines[i + 1].lstrip().startswith("- "):
                    i += 1
                    item = lines[i].lstrip()[2:].strip()
                    if item:
                        tags.append(strip_quotes(item))
                data["tags"] = tags
        elif key in ("title", "date", "company", "summary"):
            data[key] = strip_quotes(val)
        i += 1
    return data, True


def escape_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def first_heading(text: str) -> str:
    """取正文里第一个 # 一级标题，作为自由格式文档的标题。"""
    for line in text.splitlines():
        m = re.match(r"^#\s+(.+?)\s*$", line)
        if m:
            return m.group(1).strip()
    return ""


def first_quote(text: str) -> str:
    """取正文里第一行 > 引用，作为自由格式文档的一句话说明。"""
    for line in text.splitlines():
        s = line.strip()
        if s.startswith(">"):
            return s.lstrip(">").strip()
    return ""


def scan_cards(
    known_tags: set[str], known_companies: set[str]
) -> tuple[dict[str, list[dict]], list[dict], list[str]]:
    """扫描卡片目录。

    - 带 YAML frontmatter 的 md 视为卡片，进入对应模块的表格；
    - 不带 frontmatter 的 md 视为自由格式文档（方法论 / SOP 等），
      不做字段体检，统一收进「方法论 / SOP」一节。
    """
    by_module: dict[str, list[dict]] = {}
    docs: list[dict] = []
    warnings: list[str] = []

    for folder, _ in MODULES:
        dir_path = ROOT / folder
        cards: list[dict] = []
        required_fields = (
            ("title", "date", "company")
            if folder == "interviews"
            else ("title", "date", "summary")
        )
        if dir_path.exists():
            for md in sorted(dir_path.rglob("*.md")):
                if md.name.lower() == "readme.md":
                    continue
                rel = md.relative_to(ROOT).as_posix()
                meta, ok = parse_frontmatter(md)
                if not ok:
                    text = md.read_text(encoding="utf-8")
                    docs.append(
                        {
                            "rel": rel,
                            "title": first_heading(text) or md.stem,
                            "desc": first_quote(text),
                        }
                    )
                    continue
                for field in required_fields:
                    val = meta.get(field, "")
                    if not val or val in PLACEHOLDERS:
                        warnings.append(f"[待补充字段] {rel}: `{field}` 为空或仍是默认占位符")
                if folder == "interviews":
                    company = meta.get("company", "")
                    if (
                        company
                        and company not in PLACEHOLDERS
                        and known_companies
                        and company not in known_companies
                    ):
                        warnings.append(
                            f"[未收录厂牌] {rel}: 厂牌 `{company}` 不在 README.md 词表中"
                        )
                for tag in meta.get("tags", []):
                    if known_tags and tag not in known_tags:
                        warnings.append(
                            f"[未收录标签] {rel}: 标签 `{tag}` 不在 README.md 词表中"
                        )

                cards.append(
                    {
                        "rel": rel,
                        "title": meta.get("title") or md.stem,
                        "date": meta.get("date") or "",
                        "company": meta.get("company") or "",
                        "tags": meta.get("tags") or [],
                        "summary": meta.get("summary") or "",
                    }
                )
        cards.sort(key=lambda c: (c["date"], c["rel"]), reverse=True)
        by_module[folder] = cards

    return by_module, docs, warnings


def render_index(
    by_module: dict[str, list[dict]],
    docs: list[dict],
    vocab_groups: list[tuple[str, list[str]]],
    known_tags: set[str],
    company_order: list[str],
) -> str:
    total = sum(len(v) for v in by_module.values())
    counts = " · ".join(f"{label} {len(by_module[folder])}" for folder, label in MODULES)
    extra = f"，另含方法论 / SOP **{len(docs)}** 篇" if docs else ""

    lines = [
        "# 目录索引（INDEX）",
        "",
        "> 此文件由 `python3 scripts/build_index.py` 自动生成，请勿手动修改。",
        f"> 当前共收录 **{total}** 张卡片（{counts}）{extra}。",
        "",
    ]

    for folder, label in MODULES:
        lines.append(f"## {label}")
        lines.append("")
        cards = by_module[folder]
        if not cards:
            lines.append("_暂无卡片。_")
            lines.append("")
            continue
        if folder == "interviews":
            company_map: dict[str, list[dict]] = defaultdict(list)
            for c in cards:
                company_map[c["company"]].append(c)
            ordered_companies = [comp for comp in company_order if comp in company_map]
            extra_companies = sorted(
                comp for comp in company_map if comp and comp not in company_order
            )
            ordered_companies.extend(extra_companies)
            if "" in company_map:
                ordered_companies.append("")
            for comp in ordered_companies:
                display_name = comp if comp else "未填厂牌"
                group_cards = company_map[comp]
                lines.append(f"### {escape_cell(display_name)}（{len(group_cards)}）")
                lines.append("")
                lines.append("| 日期 | 标题 | 标签 |")
                lines.append("|---|---|---|")
                for c in group_cards:
                    date_s = escape_cell(c["date"]) or "-"
                    title_link = f"[{escape_cell(c['title'])}](./{c['rel']})"
                    tags_s = " ".join(f"`{escape_cell(t)}`" for t in c["tags"]) or "-"
                    lines.append(f"| {date_s} | {title_link} | {tags_s} |")
                lines.append("")
            continue
        lines.append("| 日期 | 标题 | 标签 | 一句话结论 |")
        lines.append("|---|---|---|---|")
        for c in cards:
            date_s = escape_cell(c["date"]) or "-"
            title_link = f"[{escape_cell(c['title'])}](./{c['rel']})"
            tags_s = " ".join(f"`{escape_cell(t)}`" for t in c["tags"]) or "-"
            summary_s = escape_cell(c["summary"]) or "-"
            lines.append(f"| {date_s} | {title_link} | {tags_s} | {summary_s} |")
        lines.append("")

    # 方法论 / SOP：自由格式文档，不套卡片模板，不用表格
    lines.append("## 方法论 / SOP")
    lines.append("")
    if not docs:
        lines.append("_暂无文档。_")
        lines.append("")
    else:
        for d in docs:
            desc = f" — {escape_cell(d['desc'])}" if d["desc"] else ""
            lines.append(f"- [{escape_cell(d['title'])}](./{d['rel']}){desc}")
        lines.append("")

    # 按标签视图（跨模块）
    tag_map: dict[str, list[dict]] = defaultdict(list)
    for folder, _ in MODULES:
        for c in by_module[folder]:
            for t in c["tags"]:
                tag_map[t].append(c)

    lines.append("## 按标签查看")
    lines.append("")

    if not tag_map:
        lines.append("_暂无标签记录。_")
        lines.append("")
        return "\n".join(lines)

    for group_name, group_tags in vocab_groups:
        active = [t for t in group_tags if t in tag_map]
        if not active:
            continue
        lines.append(f"### {group_name}")
        lines.append("")
        for t in active:
            links = " · ".join(
                f"[{escape_cell(c['title'])}](./{c['rel']})" for c in tag_map[t]
            )
            lines.append(f"- **`{t}`**（{len(tag_map[t])}）：{links}")
        lines.append("")

    unknown_active = sorted(t for t in tag_map if t not in known_tags)
    if unknown_active:
        lines.append("### 未收录标签（建议补充到 README.md 词表）")
        lines.append("")
        for t in unknown_active:
            links = " · ".join(
                f"[{escape_cell(c['title'])}](./{c['rel']})" for c in tag_map[t]
            )
            lines.append(f"- **`{t}`**（{len(tag_map[t])}）：{links}")
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    vocab_groups, known_tags, company_order, known_companies = load_tag_vocab()
    by_module, docs, warnings = scan_cards(known_tags, known_companies)
    content = render_index(by_module, docs, vocab_groups, known_tags, company_order)
    INDEX_PATH.write_text(content, encoding="utf-8")

    total = sum(len(v) for v in by_module.values())
    doc_note = f"，方法论 / SOP {len(docs)} 篇" if docs else ""
    print(f"✅ 已生成 INDEX.md（共收录 {total} 张卡片{doc_note}）")
    if warnings:
        print("\n体检提示（不影响目录生成，建议抽空修正）：")
        for w in warnings:
            print(f"  - {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
