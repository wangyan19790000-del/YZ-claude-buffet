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


def insert_wikilinks(
    text: str,
    current_entity: str | None,
    entity_names: list[str],
) -> tuple[str, list[str]]:
    """扫描正文，给已知实体名加 [[]]。

    规则：
    - entity_names 必须按长度降序传入
    - 同一实体在整篇内最多链 1 次
    - 跳过 current_entity 自身
    - 跳过标题行（以 # 开头）、引用行（以 > 开头）、代码块（``` 之间）
    - 不跟踪 frontmatter 状态（调用方应在剥离 --- 后传入）

    返回：(带链接的文本, 已链接实体列表)
    """
    lines = text.split("\n")
    linked: set[str] = set()
    in_code = False
    out: list[str] = []

    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith("```"):
            in_code = not in_code
            out.append(line)
            continue
        if in_code or stripped.startswith("#") or stripped.startswith(">"):
            out.append(line)
            continue

        for entity in entity_names:
            if entity == current_entity:
                continue
            if entity in linked:
                continue
            if entity not in line:
                continue
            if f"[[{entity}]]" in line:
                continue
            line = line.replace(entity, f"[[{entity}]]", 1)
            linked.add(entity)
            for other in entity_names:
                if other != entity and other in entity:
                    linked.add(other)

        out.append(line)

    return "\n".join(out), sorted(linked)
