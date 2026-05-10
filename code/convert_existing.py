import argparse
import datetime
from pathlib import Path

from config import (
    ROOT,
    RAW_CONCEPTS, RAW_COMPANIES, RAW_PEOPLE,
    WIKI_CONCEPTS, WIKI_COMPANIES, WIKI_PEOPLE,
    ENTITY_NAMES,
)
from utils import strip_existing_header, insert_wikilinks, build_frontmatter

CATEGORY_MAP = {
    "concepts":  (RAW_CONCEPTS,  WIKI_CONCEPTS,  "concept"),
    "companies": (RAW_COMPANIES, WIKI_COMPANIES, "company"),
    "people":    (RAW_PEOPLE,    WIKI_PEOPLE,    "person"),
}


def convert_one(src: Path, category: str) -> Path:
    raw_dir, wiki_dir, type_ = CATEGORY_MAP[category]
    name = src.stem
    text = src.read_text(encoding="utf-8")
    cleaned = strip_existing_header(text)
    linked_text, linked = insert_wikilinks(
        cleaned, current_entity=name, entity_names=ENTITY_NAMES
    )
    today = datetime.date.today().isoformat()
    rel_source = str(src.relative_to(ROOT)).replace("\\", "/")
    fm = build_frontmatter(
        title=name,
        type_=type_,
        date="",
        source=rel_source,
        tags=[name],
        related=linked,
        created=today,
        updated=today,
    )
    wiki_dir.mkdir(parents=True, exist_ok=True)
    dest = wiki_dir / f"{name}.md"
    dest.write_text(fm + linked_text.lstrip("\n"), encoding="utf-8")
    return dest


def convert_category(category: str, dry_run: bool = False) -> tuple[int, int]:
    raw_dir, _, _ = CATEGORY_MAP[category]
    ok, fail = 0, 0
    for src in sorted(raw_dir.glob("*.md")):
        try:
            if dry_run:
                print(f"[DRY] {src.name}")
            else:
                dest = convert_one(src, category)
                print(f"OK  {category}/{dest.name}")
            ok += 1
        except Exception as e:
            print(f"FAIL {src.name}: {e}")
            fail += 1
    return ok, fail


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--category", choices=["concepts", "companies", "people", "all"], default="all")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    cats = ["concepts", "companies", "people"] if args.category == "all" else [args.category]
    total_ok, total_fail = 0, 0
    for c in cats:
        ok, fail = convert_category(c, dry_run=args.dry_run)
        total_ok += ok
        total_fail += fail
        print(f"--- {c}: OK={ok} FAIL={fail} ---")
    print(f"=== TOTAL: OK={total_ok} FAIL={total_fail} ===")


if __name__ == "__main__":
    main()
