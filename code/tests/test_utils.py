import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils import strip_existing_header, insert_wikilinks, build_frontmatter, parse_frontmatter, extract_wikilinks

def test_strip_source_type_lines():
    text = (
        "# 护城河\n\n"
        "> **Source**: [https://example.com](https://example.com)  \n"
        "> **Type**: 概念\n\n"
        "---\n\n"
        "护城河（Economic Moat）\n"
    )
    result = strip_existing_header(text)
    assert "**Source**" not in result, "Source line should be stripped"
    assert "**Type**" not in result, "Type line should be stripped"
    assert "\n---\n" not in result, "--- separator should be stripped"
    assert "护城河（Economic Moat）" in result, "Body should remain"
    assert "# 护城河" in result, "Title should remain"
    print("PASS test_strip_source_type_lines")

def test_strip_handles_no_header():
    text = "# 标题\n\n正文"
    result = strip_existing_header(text)
    assert result == text
    print("PASS test_strip_handles_no_header")

def test_strip_only_bare_dashes():
    text = "| a | b |\n| --- | --- |\n| 1 | 2 |\n"
    result = strip_existing_header(text)
    assert "| --- | --- |" in result, "Table separator should remain"
    print("PASS test_strip_only_bare_dashes")

def test_insert_basic():
    text = "护城河保护企业。可口可乐有强品牌。"
    entities = ["可口可乐", "护城河"]
    result, linked = insert_wikilinks(text, current_entity=None, entity_names=entities)
    assert "[[护城河]]" in result
    assert "[[可口可乐]]" in result
    assert set(linked) == {"护城河", "可口可乐"}
    print("PASS test_insert_basic")

def test_insert_skip_self():
    text = "护城河是核心概念，护城河需要持续加宽。"
    entities = ["护城河"]
    result, linked = insert_wikilinks(text, current_entity="护城河", entity_names=entities)
    assert "[[护城河]]" not in result, "Should not self-link"
    assert linked == []
    print("PASS test_insert_skip_self")

def test_insert_skip_headings():
    text = "# 护城河\n\n护城河是核心概念。"
    entities = ["护城河"]
    result, linked = insert_wikilinks(text, current_entity=None, entity_names=entities)
    assert "# 护城河\n" in result, "Heading line should not be modified"
    assert "[[护城河]]" in result
    print("PASS test_insert_skip_headings")

def test_insert_skip_code_fence():
    text = "```python\nx = '护城河'\n```\n\n护城河是核心概念。"
    entities = ["护城河"]
    result, linked = insert_wikilinks(text, current_entity=None, entity_names=entities)
    assert "x = '护城河'" in result, "Code fence content should not be modified"
    assert "[[护城河]]" in result, "Out-of-fence content should be linked"
    print("PASS test_insert_skip_code_fence")

def test_insert_longest_first():
    text = "美国运通是巴菲特的爱股。"
    entities = ["美国运通", "美国"]
    result, linked = insert_wikilinks(text, current_entity=None, entity_names=entities)
    assert "[[美国运通]]" in result
    assert "[[美国]]" not in result, "Should not link sub-entity"
    assert "美国" in linked, "Sub-entity should be marked as linked to prevent re-linking"
    print("PASS test_insert_longest_first")

def test_insert_at_most_once_per_doc():
    text = "护城河第一次出现。\n护城河第二次出现。"
    entities = ["护城河"]
    result, linked = insert_wikilinks(text, current_entity=None, entity_names=entities)
    assert result.count("[[护城河]]") == 1, "Each entity links at most once"
    print("PASS test_insert_at_most_once_per_doc")

def test_insert_skip_blockquote():
    text = "> 护城河是巴菲特名言。\n护城河是核心概念。"
    entities = ["护城河"]
    result, linked = insert_wikilinks(text, current_entity=None, entity_names=entities)
    assert "> 护城河是巴菲特名言。" in result, "Blockquote should not be modified"
    assert "[[护城河]]" in result, "Non-quote line should be linked"
    print("PASS test_insert_skip_blockquote")

def test_build_frontmatter():
    fm = build_frontmatter(
        title="护城河",
        type_="concept",
        date="",
        source="巴菲特信汇总/concepts/护城河.md",
        tags=["护城河", "竞争优势"],
        related=["盖可保险", "可口可乐"],
        created="2026-05-10",
        updated="2026-05-10",
    )
    assert fm.startswith("---\n")
    assert fm.endswith("---\n")
    assert 'title: "护城河"' in fm
    assert "type: concept" in fm
    assert 'source: "巴菲特信汇总/concepts/护城河.md"' in fm
    assert "tags: [护城河, 竞争优势]" in fm
    assert 'related: ["盖可保险", "可口可乐"]' in fm
    print("PASS test_build_frontmatter")

def test_parse_frontmatter():
    text = (
        '---\n'
        'title: "护城河"\n'
        'type: concept\n'
        'date: ""\n'
        '---\n'
        '\n# 正文\n'
    )
    fm, body = parse_frontmatter(text)
    assert fm["title"] == "护城河"
    assert fm["type"] == "concept"
    assert fm["date"] == ""
    assert "# 正文" in body
    print("PASS test_parse_frontmatter")

def test_parse_no_frontmatter():
    text = "# 正文\n\n内容"
    fm, body = parse_frontmatter(text)
    assert fm == {}
    assert body == text
    print("PASS test_parse_no_frontmatter")

def test_extract_wikilinks():
    text = "提到 [[护城河]] 和 [[盖可保险]]，还有 [[护城河]] 重复。"
    links = extract_wikilinks(text)
    assert links == ["护城河", "盖可保险"], f"got {links}"
    print("PASS test_extract_wikilinks")

if __name__ == "__main__":
    test_strip_source_type_lines()
    test_strip_handles_no_header()
    test_strip_only_bare_dashes()
    test_insert_basic()
    test_insert_skip_self()
    test_insert_skip_headings()
    test_insert_skip_code_fence()
    test_insert_longest_first()
    test_insert_at_most_once_per_doc()
    test_insert_skip_blockquote()
    test_build_frontmatter()
    test_parse_frontmatter()
    test_parse_no_frontmatter()
    test_extract_wikilinks()
    print("All utils tests passed.")
