import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import ROOT, RAW_CONCEPTS, RAW_COMPANIES, RAW_PEOPLE, ENTITY_NAMES, KNOWN_HEADINGS, INGEST_TARGETS

def test_paths_exist():
    assert ROOT.exists(), f"ROOT not found: {ROOT}"
    assert RAW_CONCEPTS.exists(), f"RAW_CONCEPTS not found: {RAW_CONCEPTS}"
    assert RAW_COMPANIES.exists(), f"RAW_COMPANIES not found: {RAW_COMPANIES}"
    assert RAW_PEOPLE.exists(), f"RAW_PEOPLE not found: {RAW_PEOPLE}"
    print("PASS test_paths_exist")

def test_entity_names():
    assert len(ENTITY_NAMES) == 117, f"Expected 117 entities, got {len(ENTITY_NAMES)}"
    for i in range(len(ENTITY_NAMES) - 1):
        assert len(ENTITY_NAMES[i]) >= len(ENTITY_NAMES[i+1]), "Not sorted by length desc"
    assert "护城河" in ENTITY_NAMES
    assert "盖可保险" in ENTITY_NAMES
    assert "芒格" in ENTITY_NAMES
    print("PASS test_entity_names")

def test_known_headings():
    assert "概念解析" in KNOWN_HEADINGS
    assert "公司简介" in KNOWN_HEADINGS
    print("PASS test_known_headings")

def test_ingest_targets():
    assert len(INGEST_TARGETS) == 4
    types = [t["wiki_type"] for t in INGEST_TARGETS]
    assert "interview-summary" in types
    assert "letter-summary" in types
    print("PASS test_ingest_targets")

if __name__ == "__main__":
    test_paths_exist()
    test_entity_names()
    test_known_headings()
    test_ingest_targets()
    print("All config tests passed.")
