import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fix_paragraphs import split_long_paragraph, fix_text

def test_short_line_unchanged():
    line = "这是一句话。"
    assert split_long_paragraph(line) == line
    print("PASS test_short_line_unchanged")

def test_long_line_split_at_period():
    line = "句一。" * 60
    result = split_long_paragraph(line)
    assert "\n\n" in result
    print("PASS test_long_line_split_at_period")

def test_skip_in_quoted_period():
    line = "他说" + "'今天很好。'" + ("然后离开。" * 30)
    result = split_long_paragraph(line)
    assert "今天很好。'\n\n" not in result
    print("PASS test_skip_in_quoted_period")

def test_fix_text_skips_code_fence():
    text = "```\n超长代码行" + "x" * 200 + "。\n```"
    result = fix_text(text)
    assert result == text, "code fence content unchanged"
    print("PASS test_fix_text_skips_code_fence")

if __name__ == "__main__":
    test_short_line_unchanged()
    test_long_line_split_at_period()
    test_skip_in_quoted_period()
    test_fix_text_skips_code_fence()
    print("All fix_paragraphs tests passed.")
