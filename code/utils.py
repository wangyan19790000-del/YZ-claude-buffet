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


def build_frontmatter(
    title: str,
    type_: str,
    date: str,
    source: str,
    tags: list[str],
    related: list[str],
    created: str,
    updated: str,
) -> str:
    """构造 YAML frontmatter 字符串（含两端 --- 与末尾换行）。

    - title/source 双引号包裹
    - date 允许空字符串（输出 'date: ""'）
    - tags 用裸数组（中文不需引号）
    - related 用双引号数组
    """
    tags_str = ", ".join(tags)
    related_str = ", ".join(f'"{r}"' for r in related)
    return (
        "---\n"
        f'title: "{title}"\n'
        f"type: {type_}\n"
        f'date: "{date}"\n'
        f'source: "{source}"\n'
        f"tags: [{tags_str}]\n"
        f"related: [{related_str}]\n"
        f"created: {created}\n"
        f"updated: {updated}\n"
        "---\n"
    )


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """从字符串解析 frontmatter；不依赖 PyYAML。

    返回 (frontmatter dict, body)；无 frontmatter 时返回 ({}, text)。
    仅支持简单 'key: value' 行，value 是字符串/数组的字面表示。
    """
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    fm_block = text[4:end]
    body = text[end + 5:]
    fm: dict[str, object] = {}
    for line in fm_block.split("\n"):
        if ":" not in line:
            continue
        key, _, val = line.partition(":")
        key = key.strip()
        val = val.strip()
        if val.startswith('"') and val.endswith('"'):
            val = val[1:-1]
        elif val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            if not inner:
                val = []
            else:
                items = []
                for item in inner.split(","):
                    item = item.strip()
                    if item.startswith('"') and item.endswith('"'):
                        item = item[1:-1]
                    items.append(item)
                val = items
        fm[key] = val
    return fm, body


_WIKILINK_RE = re.compile(r"\[\[([^\[\]]+?)\]\]")


def extract_wikilinks(text: str) -> list[str]:
    """从文本中抽取所有 [[实体名]]，去重保序。"""
    seen = set()
    out = []
    for m in _WIKILINK_RE.finditer(text):
        name = m.group(1)
        if name not in seen:
            seen.add(name)
            out.append(name)
    return out
