import argparse
from pathlib import Path

from config import WIKI_ROOT, KNOWN_HEADINGS


def fix_text(text: str) -> str:
    lines = text.split("\n")
    out: list[str] = []
    in_code = False
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            out.append(line)
            continue
        if in_code:
            out.append(line)
            continue
        if stripped in KNOWN_HEADINGS:
            if out and out[-1].strip() != "":
                out.append("")
            out.append(f"## {stripped}")
            if i + 1 < len(lines) and lines[i + 1].strip() != "":
                out.append("")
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
