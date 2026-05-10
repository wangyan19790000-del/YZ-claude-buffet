import sys
import shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from convert_existing import convert_one
from config import RAW_CONCEPTS, WIKI_CONCEPTS

def test_convert_huchenghe():
    src = RAW_CONCEPTS / "护城河.md"
    assert src.exists(), f"raw missing: {src}"
    dest = WIKI_CONCEPTS / "护城河.md"
    if dest.exists():
        dest.unlink()

    convert_one(src, category="concepts")

    assert dest.exists(), "wiki file not created"
    content = dest.read_text(encoding="utf-8")
    assert content.startswith("---\n"), "must start with frontmatter"
    assert 'title: "护城河"' in content
    assert "type: concept" in content
    assert "**Source**" not in content, "Source line should be stripped"
    assert "**Type**" not in content, "Type line should be stripped"
    assert "[[护城河]]" not in content, "Should not self-link"
    assert "[[" in content, "Should have at least one wikilink"
    print("PASS test_convert_huchenghe")

if __name__ == "__main__":
    test_convert_huchenghe()
    print("All convert tests passed.")
