import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fix_headings import is_likely_heading, fix_text

def test_likely_heading_short_line():
    lines = ["", "概念解析", "正文..."]
    assert is_likely_heading(lines, idx=1)
    print("PASS test_likely_heading_short_line")

def test_not_heading_ending_with_period():
    lines = ["", "这是一句完整的话。", "下一句"]
    assert not is_likely_heading(lines, idx=1)
    print("PASS test_not_heading_ending_with_period")

def test_not_heading_already_marked():
    lines = ["", "## 概念解析", "正文"]
    assert not is_likely_heading(lines, idx=1)
    print("PASS test_not_heading_already_marked")

def test_not_heading_list_item():
    lines = ["", "- 第一条", "正文"]
    assert not is_likely_heading(lines, idx=1)
    print("PASS test_not_heading_list_item")

def test_fix_text_inserts_marker():
    text = "前文。\n\n概念解析\n正文段落。"
    result = fix_text(text)
    assert "## 概念解析" in result
    print("PASS test_fix_text_inserts_marker")

if __name__ == "__main__":
    test_likely_heading_short_line()
    test_not_heading_ending_with_period()
    test_not_heading_already_marked()
    test_not_heading_list_item()
    test_fix_text_inserts_marker()
    print("All fix_headings tests passed.")
