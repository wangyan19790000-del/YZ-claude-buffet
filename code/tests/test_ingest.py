import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from ingest import (
    load_env, build_system_prompt, build_user_prompt,
    validate_response, ingest_one, IngestContext,
)

def test_load_env_basic():
    tmp = Path(tempfile.mkdtemp())
    env = tmp / ".env"
    env.write_text(
        "ANTHROPIC_API_KEY=sk-test\n"
        "ANTHROPIC_BASE_URL=https://api.example.com\n"
        "ANTHROPIC_MODEL=claude-sonnet-4-5\n"
        "# comment line\n"
        "EMPTY=\n",
        encoding="utf-8",
    )
    cfg = load_env(env)
    assert cfg["ANTHROPIC_API_KEY"] == "sk-test"
    assert cfg["ANTHROPIC_BASE_URL"] == "https://api.example.com"
    assert cfg["ANTHROPIC_MODEL"] == "claude-sonnet-4-5"
    assert cfg["EMPTY"] == ""
    assert "# comment line" not in cfg
    print("PASS test_load_env_basic")

def test_build_system_prompt_contains_schema():
    sp = build_system_prompt(["护城河", "盖可保险", "芒格"])
    assert "## 核心要点" in sp
    assert "## 详细摘要" in sp
    assert "## 原文金句" in sp
    assert "护城河" in sp
    assert "盖可保险" in sp
    print("PASS test_build_system_prompt_contains_schema")

def test_build_user_prompt():
    up = build_user_prompt(
        rel_path="巴菲特访谈/2023年伯克希尔股东大会.md",
        title="2023年伯克希尔股东大会",
        raw="正文内容",
    )
    assert "【源文件】巴菲特访谈/2023年伯克希尔股东大会.md" in up
    assert "【建议标题】2023年伯克希尔股东大会" in up
    assert "正文内容" in up
    print("PASS test_build_user_prompt")

def test_validate_response_ok():
    text = "# 标题\n\n## 核心要点\n- a\n\n## 详细摘要\n正文\n\n## 原文金句\n> 'x'\n"
    ok, reason = validate_response(text)
    assert ok, reason
    print("PASS test_validate_response_ok")

def test_validate_response_no_title():
    text = "## 核心要点\n- a\n\n## 详细摘要\n\n## 原文金句\n"
    ok, reason = validate_response(text)
    assert not ok
    print("PASS test_validate_response_no_title")

def test_validate_response_missing_section():
    text = "# 标题\n\n## 核心要点\n- a\n"
    ok, reason = validate_response(text)
    assert not ok
    print("PASS test_validate_response_missing_section")


class _MockContent:
    def __init__(self, text):
        self.text = text


class _MockUsage:
    def __init__(self):
        self.input_tokens = 100
        self.output_tokens = 50


class _MockResponse:
    def __init__(self, text):
        self.content = [_MockContent(text)]
        self.usage = _MockUsage()


class _MockMessages:
    def __init__(self, outer):
        self.outer = outer

    def create(self, **kw):
        idx = self.outer.calls
        self.outer.calls += 1
        return _MockResponse(self.outer.responses[idx])


class MockClient:
    def __init__(self, responses: list[str]):
        self.responses = responses
        self.calls = 0
        self.messages = _MockMessages(self)


def test_ingest_one_success():
    tmp = Path(tempfile.mkdtemp())
    src = tmp / "src.md"
    src.write_text("原文内容很多很多。", encoding="utf-8")
    dest = tmp / "dest.md"
    log = tmp / "log.md"

    body = (
        "# 测试摘要\n\n"
        "## 核心要点\n- 第一条\n\n"
        "## 详细摘要\n压缩后的内容。\n\n"
        "## 提到的概念\n[[护城河]]\n\n"
        "## 提到的公司\n无\n\n"
        "## 提到的人物\n无\n\n"
        "## 原文金句\n> '一句'\n"
    )
    ctx = IngestContext(
        client=MockClient([body]),
        model="claude-sonnet-4-5",
        system_prompt="SYS",
        log_file=log,
        force=False,
    )
    rc = ingest_one(
        ctx=ctx,
        src=src,
        dest=dest,
        wiki_type="interview-summary",
        rel_source="src.md",
        date_str="2023-01-01",
    )
    assert rc == "OK", rc
    assert dest.exists()
    out = dest.read_text(encoding="utf-8")
    assert out.startswith("---\n")
    assert "## 核心要点" in out
    assert "[[护城河]]" in out
    print("PASS test_ingest_one_success")


def test_ingest_one_skip_existing():
    tmp = Path(tempfile.mkdtemp())
    src = tmp / "s.md"
    src.write_text("x", encoding="utf-8")
    dest = tmp / "d.md"
    dest.write_text("already here", encoding="utf-8")
    ctx = IngestContext(
        client=MockClient([]),
        model="m",
        system_prompt="SYS",
        log_file=tmp / "log.md",
        force=False,
    )
    rc = ingest_one(ctx=ctx, src=src, dest=dest, wiki_type="t", rel_source="s.md", date_str="")
    assert rc == "SKIP"
    print("PASS test_ingest_one_skip_existing")


def test_ingest_one_validation_fail():
    tmp = Path(tempfile.mkdtemp())
    src = tmp / "s.md"
    src.write_text("x", encoding="utf-8")
    dest = tmp / "d.md"
    bad = "缺少 # 标题"
    ctx = IngestContext(
        client=MockClient([bad]),
        model="m",
        system_prompt="SYS",
        log_file=tmp / "log.md",
        force=False,
    )
    rc = ingest_one(ctx=ctx, src=src, dest=dest, wiki_type="t", rel_source="s.md", date_str="")
    assert rc == "FAIL"
    assert not dest.exists(), "FAIL should not write dest"
    print("PASS test_ingest_one_validation_fail")


if __name__ == "__main__":
    test_load_env_basic()
    test_build_system_prompt_contains_schema()
    test_build_user_prompt()
    test_validate_response_ok()
    test_validate_response_no_title()
    test_validate_response_missing_section()
    test_ingest_one_success()
    test_ingest_one_skip_existing()
    test_ingest_one_validation_fail()
    print("All ingest tests passed.")
