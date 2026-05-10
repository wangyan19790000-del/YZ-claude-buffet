import argparse
import datetime
from pathlib import Path

from config import WIKI_ROOT, INDEX_FILE
from utils import parse_frontmatter

TYPE_ORDER = [
    ("concept", "投资概念"),
    ("company", "公司"),
    ("person", "人物"),
    ("interview-summary", "访谈与演讲"),
    ("letter-summary", "致股东信与合伙人信"),
]

EXCLUDE_NAMES = {"index.md", "README.md", "SCHEMA.md", "log.md"}


def collect_pages(base: Path) -> list[dict]:
    pages = []
    for p in base.rglob("*.md"):
        if p.name in EXCLUDE_NAMES:
            continue
        text = p.read_text(encoding="utf-8")
        fm, _ = parse_frontmatter(text)
        if not fm:
            continue
        pages.append({
            "title": fm.get("title", p.stem),
            "type": fm.get("type", "unknown"),
            "date": fm.get("date", ""),
            "rel_path": str(p.relative_to(base)).replace("\\", "/"),
        })
    return pages


def build_index_text(pages: list[dict]) -> str:
    out = []
    today = datetime.date.today().isoformat()
    out.append("# YZ-巴菲特知识库 · 索引\n")
    out.append(f"_自动生成 · 共 {len(pages)} 页 · 更新于 {today}_\n")
    grouped: dict[str, list[dict]] = {}
    for pg in pages:
        grouped.setdefault(pg["type"], []).append(pg)
    for type_, label in TYPE_ORDER:
        items = grouped.get(type_, [])
        if not items:
            continue
        out.append(f"\n## {label} ({len(items)})\n")
        out.append("| 标题 | 日期 | 路径 |")
        out.append("| --- | --- | --- |")
        for pg in sorted(items, key=lambda x: (x["date"], x["title"])):
            out.append(f'| [[{pg["title"]}]] | {pg["date"] or "-"} | `{pg["rel_path"]}` |')
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(WIKI_ROOT))
    args = ap.parse_args()
    base = Path(args.dir)
    pages = collect_pages(base)
    text = build_index_text(pages)
    INDEX_FILE.write_text(text, encoding="utf-8")
    print(f"Index rebuilt: {len(pages)} pages → {INDEX_FILE}")


if __name__ == "__main__":
    main()
