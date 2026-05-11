from __future__ import annotations
import argparse
import datetime
import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from utils import build_frontmatter, extract_wikilinks


def load_env(env_path: Path) -> dict[str, str]:
    """从 .env 纯字符串解析（不依赖 python-dotenv）。"""
    cfg: dict[str, str] = {}
    if not env_path.exists():
        return cfg
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, _, val = line.partition("=")
        cfg[key.strip()] = val.strip()
    return cfg


SYSTEM_TEMPLATE = """你是巴菲特知识库的内容工程师。任务：把一篇巴菲特原文压缩成
20%-30% 长度的中文摘要页，严格遵循骨架（缺一不可）：

# <标题>

## 核心要点
- 4-6 条要点，每条 ≤2 行

## 详细摘要
（自然分段，保留巴菲特原话的关键比喻和核心论证逻辑）

## 提到的概念
[[概念A]]、[[概念B]]

## 提到的公司
[[公司A]]、[[公司B]]

## 提到的人物
[[人物A]]

## 原文金句
> "原文一句"
> ——出处

> "原文另一句"

【双向链接规则】
- 仅当实体出现在以下名单中时才用 [[]] 包裹：
{ENTITY_LIST}
- 同一实体最多链一次
- 不要在标题、引用、列表项中链接
- "提到的XX"小节列出该篇真实出现的实体；如该类没有，写"无"

【风格】
- 全中文输出，不要解释、不要前后语、不要 ```markdown``` 包裹
- 直接输出最终 Markdown，从 # 标题 开始
"""


def build_system_prompt(entity_names: list[str]) -> str:
    listing = "、".join(entity_names)
    return SYSTEM_TEMPLATE.replace("{ENTITY_LIST}", listing)


def build_user_prompt(rel_path: str, title: str, raw: str) -> str:
    return (
        f"【源文件】{rel_path}\n"
        f"【建议标题】{title}\n"
        f"【原文】\n{raw}"
    )


REQUIRED_SECTIONS = ["## 核心要点", "## 详细摘要", "## 原文金句"]


def validate_response(text: str) -> tuple[bool, str]:
    if not text.lstrip().startswith("# "):
        return False, "missing top-level # title"
    for sec in REQUIRED_SECTIONS:
        if sec not in text:
            return False, f"missing section: {sec}"
    return True, "ok"


@dataclass
class IngestContext:
    client: object
    model: str
    system_prompt: str
    log_file: Path
    force: bool


def _append_log(log_file: Path, status: str, file_label: str, tin: int, tout: int, note: str = "-"):
    if not log_file.exists():
        log_file.parent.mkdir(parents=True, exist_ok=True)
        log_file.write_text(
            "# 摄取日志\n\n| 时间 | 状态 | 文件 | 输入tokens | 输出tokens | 备注 |\n"
            "| --- | --- | --- | --- | --- | --- |\n",
            encoding="utf-8",
        )
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with log_file.open("a", encoding="utf-8") as f:
        f.write(f"| {ts} | {status} | {file_label} | {tin} | {tout} | {note} |\n")


def _call_with_retry(client, model: str, system: str, user: str, max_retries: int = 3):
    delays = [1, 4, 16]
    last_exc = None
    for attempt in range(max_retries):
        try:
            return client.messages.create(
                model=model,
                max_tokens=8192,
                system=system,
                messages=[{"role": "user", "content": user}],
            )
        except Exception as e:
            last_exc = e
            msg = str(e).lower()
            if "429" in msg or "rate" in msg:
                time.sleep(30)
            elif attempt < max_retries - 1:
                time.sleep(delays[attempt])
    raise last_exc


def ingest_one(
    ctx: IngestContext,
    src: Path,
    dest: Path,
    wiki_type: str,
    rel_source: str,
    date_str: str,
) -> str:
    file_label = f"{dest.parent.name}/{dest.stem}"
    if dest.exists() and not ctx.force:
        _append_log(ctx.log_file, "SKIP", file_label, 0, 0, "already exists")
        return "SKIP"

    raw = src.read_text(encoding="utf-8")
    user = build_user_prompt(rel_path=rel_source, title=src.stem, raw=raw)

    try:
        resp = _call_with_retry(ctx.client, ctx.model, ctx.system_prompt, user)
    except Exception as e:
        _append_log(ctx.log_file, "FAIL", file_label, 0, 0, f"api error: {e}")
        return "FAIL"

    text = ""
    for block in resp.content:
        if getattr(block, "type", None) == "text" or hasattr(block, "text"):
            t = getattr(block, "text", None)
            if t:
                text = t
                break
    if not text:
        _append_log(ctx.log_file, "FAIL", file_label, 0, 0, "no text block in response")
        return "FAIL"
    tin = getattr(resp.usage, "input_tokens", 0)
    tout = getattr(resp.usage, "output_tokens", 0)

    ok, reason = validate_response(text)
    if not ok:
        _append_log(ctx.log_file, "FAIL", file_label, tin, tout, reason)
        return "FAIL"

    today = datetime.date.today().isoformat()
    related = extract_wikilinks(text)
    fm = build_frontmatter(
        title=src.stem,
        type_=wiki_type,
        date=date_str,
        source=rel_source,
        tags=[src.stem],
        related=related,
        created=today,
        updated=today,
    )
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(fm + text.lstrip("\n"), encoding="utf-8")
    _append_log(ctx.log_file, "OK", file_label, tin, tout)
    return "OK"


def _filename_year(name: str) -> str:
    m = re.match(r"^(\d{4})", name)
    return f"{m.group(1)}-01-01" if m else ""


def _build_anthropic_client(env: dict):
    from anthropic import Anthropic
    kwargs = {"api_key": env.get("ANTHROPIC_API_KEY"), "timeout": 600.0}
    base = env.get("ANTHROPIC_BASE_URL")
    if base:
        kwargs["base_url"] = base
    return Anthropic(**kwargs)


def _resolve_target(src_dir: Path):
    from config import INGEST_TARGETS
    for tgt in INGEST_TARGETS:
        if src_dir == tgt["src_dir"]:
            return tgt
    raise ValueError(f"Unknown src_dir: {src_dir}; must be one of INGEST_TARGETS")


def _process_dir(ctx: IngestContext, target: dict, limit, dry_run: bool, sleep_s: float = 1.0):
    from config import ROOT, RAW_INTERVIEWS
    src_dir = target["src_dir"]
    dest_dir = target["dest_dir"]
    wiki_type = target["wiki_type"]

    files = sorted(src_dir.glob("*.md"))
    if src_dir == RAW_INTERVIEWS:
        files = [f for f in files if f.name != "SUMMARY.md"]
    if limit:
        files = files[:limit]

    ok = skip = fail = 0
    for src in files:
        rel_source = str(src.relative_to(ROOT)).replace("\\", "/")
        date_str = _filename_year(src.stem)
        dest = dest_dir / src.name

        if dry_run:
            est_in = len(src.read_text(encoding='utf-8')) // 4
            print(f"[DRY] {src.name}  ~{est_in} input tokens")
            continue

        rc = ingest_one(
            ctx=ctx, src=src, dest=dest,
            wiki_type=wiki_type, rel_source=rel_source, date_str=date_str,
        )
        print(f"{rc}  {src.name}")
        if rc == "OK":
            ok += 1
        elif rc == "SKIP":
            skip += 1
        else:
            fail += 1
        time.sleep(sleep_s)
    return ok, skip, fail


def main():
    from config import ROOT, ENTITY_NAMES, INGEST_TARGETS, LOG_FILE, RAW_LETTERS

    ap = argparse.ArgumentParser()
    ap.add_argument("--file", help="single raw file relative to buffet/")
    ap.add_argument("--dir", help="raw dir relative to buffet/, e.g. 巴菲特访谈")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    env = load_env(ROOT / ".env")
    if not args.dry_run and not env.get("ANTHROPIC_API_KEY"):
        print("ERROR: ANTHROPIC_API_KEY missing in .env")
        sys.exit(1)

    client = _build_anthropic_client(env) if not args.dry_run else None
    model = env.get("ANTHROPIC_MODEL", "claude-sonnet-4-5")
    system = build_system_prompt(ENTITY_NAMES)
    ctx = IngestContext(
        client=client, model=model,
        system_prompt=system, log_file=LOG_FILE, force=args.force,
    )

    targets: list[dict] = []
    if args.all:
        targets = INGEST_TARGETS
    elif args.dir:
        d = (ROOT / args.dir).resolve()
        if d == RAW_LETTERS.resolve():
            targets = [t for t in INGEST_TARGETS if t["wiki_type"] == "letter-summary"]
        else:
            targets = [_resolve_target(d)]
    elif args.file:
        f = (ROOT / args.file).resolve()
        target = _resolve_target(f.parent)
        rel_source = str(f.relative_to(ROOT)).replace("\\", "/")
        date_str = _filename_year(f.stem)
        dest = target["dest_dir"] / f.name
        rc = ingest_one(
            ctx=ctx, src=f, dest=dest,
            wiki_type=target["wiki_type"], rel_source=rel_source, date_str=date_str,
        )
        print(f"{rc} {f.name}")
        return
    else:
        ap.error("must provide --file, --dir, or --all")

    total_ok = total_skip = total_fail = 0
    for t in targets:
        print(f"\n=== {t['src_dir'].name} → {t['dest_dir'].relative_to(ROOT)} ===")
        ok, skip, fail = _process_dir(ctx, t, args.limit, args.dry_run)
        total_ok += ok
        total_skip += skip
        total_fail += fail
    print(f"\n=== TOTAL: OK={total_ok} SKIP={total_skip} FAIL={total_fail} ===")


if __name__ == "__main__":
    main()
