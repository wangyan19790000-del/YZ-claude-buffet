from pathlib import Path

ROOT = Path(__file__).parent.parent

RAW_CONCEPTS   = ROOT / "巴菲特信汇总" / "concepts"
RAW_COMPANIES  = ROOT / "巴菲特信汇总" / "companies"
RAW_PEOPLE     = ROOT / "巴菲特信汇总" / "people"
RAW_LETTERS    = ROOT / "巴菲特信汇总" / "letters"
RAW_INTERVIEWS = ROOT / "巴菲特访谈"

WIKI_ROOT       = ROOT / "wiki"
WIKI_CONCEPTS   = WIKI_ROOT / "concepts"
WIKI_COMPANIES  = WIKI_ROOT / "companies"
WIKI_PEOPLE     = WIKI_ROOT / "people"
WIKI_LETTERS    = WIKI_ROOT / "letters"
WIKI_INTERVIEWS = WIKI_ROOT / "interviews"

LOG_FILE    = WIKI_ROOT / "log.md"
INDEX_FILE  = WIKI_ROOT / "index.md"
SCHEMA_FILE = WIKI_ROOT / "SCHEMA.md"


def _load_entity_names() -> list[str]:
    names = []
    for d in [RAW_CONCEPTS, RAW_COMPANIES, RAW_PEOPLE]:
        for f in d.glob("*.md"):
            names.append(f.stem)
    return sorted(names, key=len, reverse=True)


ENTITY_NAMES: list[str] = _load_entity_names()

KNOWN_HEADINGS: list[str] = [
    "概念解析", "定义与起源", "核心要义", "实践应用",
    "公司简介", "投资故事", "巴菲特评价精选",
    "人物简介", "投资关系", "历史背景",
    "主要观点", "关键决策", "重要引述",
]

INGEST_TARGETS = [
    {
        "src_dir":  RAW_INTERVIEWS,
        "dest_dir": WIKI_INTERVIEWS,
        "wiki_type": "interview-summary",
        "date_extractor": "filename_year",
    },
    {
        "src_dir":  RAW_LETTERS / "partnership",
        "dest_dir": WIKI_LETTERS / "partnership",
        "wiki_type": "letter-summary",
        "date_extractor": "filename_year",
    },
    {
        "src_dir":  RAW_LETTERS / "berkshire",
        "dest_dir": WIKI_LETTERS / "berkshire",
        "wiki_type": "letter-summary",
        "date_extractor": "filename_year",
    },
    {
        "src_dir":  RAW_LETTERS / "special",
        "dest_dir": WIKI_LETTERS / "special",
        "wiki_type": "letter-summary",
        "date_extractor": "filename_year",
    },
]
