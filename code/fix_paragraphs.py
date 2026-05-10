import argparse
from pathlib import Path

from config import WIKI_ROOT

LONG_THRESHOLD = 150
OPEN_QUOTES = "\"'“‘（("
CLOSE_QUOTES = "\"'”’）)"


def split_long_paragraph(line: str) -> str:
    """超 150 字符的中文段落，在 '。' 后切空行（跳过引号/括号内）。"""
    if len(line) <= LONG_THRESHOLD:
        return line
    out = []
    depth = 0
    i = 0
    buf = []
    while i < len(line):
        ch = line[i]
        buf.append(ch)
        if ch in OPEN_QUOTES:
            depth += 1
        elif ch in CLOSE_QUOTES:
            depth = max(0, depth - 1)
        elif ch == "。" and depth == 0:
            if i < len(line) - 1:
                out.append("".join(buf))
                buf = []
        i += 1
    if buf:
        out.append("".join(buf))
    return "\n\n".join(out)


def fix_text(text: str) -> str:
    lines = text.split("\n")
    out: list[str] = []
    in_code = False
    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith("```"):
            in_code = not in_code
            out.append(line)
            continue
        if in_code or stripped.startswith("#") or stripped.startswith(">"):
            out.append(line)
            continue
        if len(line) > LONG_THRESHOLD:
            out.append(split_long_paragraph(line))
        else:
            out.append(line)
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(WIKI_ROOT))
    args = ap.parse_args()
    base = Path(args.dir)
    n = 0
    for p in base.rglob("*.md"):
        text = p.read_text(encoding="utf-8")
        fixed = fix_text(text)
        if fixed != text:
            p.write_text(fixed, encoding="utf-8")
            n += 1
            print(f"FIX {p.relative_to(base)}")
    print(f"Modified {n} files")


if __name__ == "__main__":
    main()
