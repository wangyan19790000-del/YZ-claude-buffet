import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils import strip_existing_header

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

if __name__ == "__main__":
    test_strip_source_type_lines()
    test_strip_handles_no_header()
    test_strip_only_bare_dashes()
    print("All utils tests passed.")
