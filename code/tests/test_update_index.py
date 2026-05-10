import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from update_index import build_index_text

def test_build_index_text_groups_by_type():
    pages = [
        {"title": "护城河", "type": "concept", "date": "", "rel_path": "concepts/护城河.md"},
        {"title": "盖可保险", "type": "company", "date": "", "rel_path": "companies/盖可保险.md"},
        {"title": "1986 巴菲特致股东信", "type": "letter-summary", "date": "1986-01-01",
         "rel_path": "letters/berkshire/1986 巴菲特致股东信.md"},
    ]
    text = build_index_text(pages)
    assert "## 投资概念" in text or "## concept" in text
    assert "## 公司" in text or "## company" in text
    assert "[[护城河]]" in text
    assert "[[盖可保险]]" in text
    assert "[[1986 巴菲特致股东信]]" in text
    print("PASS test_build_index_text_groups_by_type")

if __name__ == "__main__":
    test_build_index_text_groups_by_type()
    print("All update_index tests passed.")
