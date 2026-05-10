import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fix_headings2 import fix_text

def test_whitelist_hit():
    text = "前文\n概念解析\n下文"
    result = fix_text(text)
    assert "## 概念解析" in result
    print("PASS test_whitelist_hit")

def test_already_marked_skipped():
    text = "前文\n## 公司简介\n下文"
    result = fix_text(text)
    assert "## ## 公司简介" not in result
    assert "## 公司简介" in result
    print("PASS test_already_marked_skipped")

def test_ensures_blank_lines_around():
    text = "前文一行\n核心要义\n下文一行"
    result = fix_text(text)
    lines = result.split("\n")
    idx = lines.index("## 核心要义")
    assert lines[idx - 1] == "", "blank line before heading"
    assert lines[idx + 1] == "", "blank line after heading"
    print("PASS test_ensures_blank_lines_around")

if __name__ == "__main__":
    test_whitelist_hit()
    test_already_marked_skipped()
    test_ensures_blank_lines_around()
    print("All fix_headings2 tests passed.")
