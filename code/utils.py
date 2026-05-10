import re


def strip_existing_header(text: str) -> str:
    """删除 raw 文件中的 '> **Source**'、'> **Type**' 行和纯 '---' 分隔行。

    保留 markdown 表格的 '| --- |' 行（含 |）。此函数针对 raw 文本，无 frontmatter。
    """
    out = []
    for line in text.split("\n"):
        stripped = line.strip()
        if stripped.startswith("> **Source**"):
            continue
        if stripped.startswith("> **Type**"):
            continue
        if stripped == "---":
            continue
        out.append(line)
    return "\n".join(out)
