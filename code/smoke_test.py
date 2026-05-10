"""端到端冒烟自检：在所有依赖完成后运行。

不引入 pytest，单脚本自校验。
"""
from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from config import (
    ENTITY_NAMES, RAW_CONCEPTS, RAW_LETTERS,
    WIKI_INTERVIEWS, WIKI_LETTERS, WIKI_CONCEPTS,
    WIKI_COMPANIES, WIKI_PEOPLE,
)
from utils import insert_wikilinks, parse_frontmatter
from ingest import build_system_prompt, build_user_prompt, validate_response


def smoke_1_entity_count():
    assert len(ENTITY_NAMES) == 117, f"expected 117, got {len(ENTITY_NAMES)}"
    print(f"[1/4] OK ENTITY_NAMES = {len(ENTITY_NAMES)}")


def smoke_2_insert_wikilinks_against_real_concept():
    src = RAW_CONCEPTS / "护城河.md"
    text = src.read_text(encoding="utf-8")
    linked, names = insert_wikilinks(text, current_entity="护城河", entity_names=ENTITY_NAMES)
    assert "[[" in linked, "no wikilinks inserted"
    assert "护城河" not in names, "must skip self"
    print(f"[2/4] OK 插入 {len(names)} 个 wikilinks，跳过自身")


def smoke_3_prompt_roundtrip():
    src = next((RAW_LETTERS / "berkshire").glob("1986*"), None)
    if src is None:
        print("[3/4] SKIP no 1986 letter")
        return
    raw = src.read_text(encoding="utf-8")
    sys_p = build_system_prompt(ENTITY_NAMES)
    user_p = build_user_prompt(rel_path=str(src), title=src.stem, raw=raw)
    assert "## 核心要点" in sys_p
    assert src.stem in user_p
    assert raw[:50] in user_p
    print(f"[3/4] OK prompt 拼接合法 (system={len(sys_p)} chars, user={len(user_p)} chars)")


def smoke_4_existing_wiki_pages_valid():
    checked = 0
    issues = []
    for d in [WIKI_CONCEPTS, WIKI_COMPANIES, WIKI_PEOPLE, WIKI_INTERVIEWS, WIKI_LETTERS]:
        if not d.exists():
            continue
        for p in d.rglob("*.md"):
            text = p.read_text(encoding="utf-8")
            fm, body = parse_frontmatter(text)
            if not fm:
                issues.append(f"{p}: no frontmatter")
                continue
            for k in ("title", "type", "source", "created"):
                if not fm.get(k):
                    issues.append(f"{p}: missing {k}")
            if fm.get("type") in ("letter-summary", "interview-summary"):
                check_text = body if body.lstrip().startswith("# ") else "# " + body
                ok, reason = validate_response(check_text)
                if not ok:
                    issues.append(f"{p}: body invalid ({reason})")
            checked += 1
    if issues:
        print(f"[4/4] FAIL ({checked} checked, {len(issues)} issues)")
        for i in issues[:5]:
            print(f"   - {i}")
        if len(issues) > 5:
            print(f"   ... {len(issues) - 5} more")
        sys.exit(1)
    print(f"[4/4] OK 检查 {checked} 页 frontmatter 与摘要骨架")


if __name__ == "__main__":
    smoke_1_entity_count()
    smoke_2_insert_wikilinks_against_real_concept()
    smoke_3_prompt_roundtrip()
    smoke_4_existing_wiki_pages_valid()
    print("\n=== Smoke test PASSED ===")
