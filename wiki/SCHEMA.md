# YZ-巴菲特知识库 · 内容规范

本文档对人和 LLM 同时可读。ingest.py 会把核心规则注入 system prompt。

## 1. 文件类型

| type | 来源 | 目录 |
|---|---|---|
| concept | 本地转换 | wiki/concepts/ |
| company | 本地转换 | wiki/companies/ |
| person  | 本地转换 | wiki/people/ |
| letter-summary    | LLM 摄取 | wiki/letters/{partnership,berkshire,special}/ |
| interview-summary | LLM 摄取 | wiki/interviews/ |
| insight | （A 阶段不产出，预留） | wiki/insights/ |

## 2. Frontmatter（强制）

```yaml
---
title: "护城河"
type: concept
date: ""                     # letter/interview = YYYY-01-01；其他 = ""
source: "巴菲特信汇总/concepts/护城河.md"
tags: [护城河, 竞争优势]
related: ["盖可保险", "可口可乐"]
created: 2026-05-10
updated: 2026-05-10
---
```

## 3. 摘要页骨架（letters / interviews）

```
# <标题>

## 核心要点
- 4-6 条，每条 ≤2 行

## 详细摘要
（自然分段，原文 20-30% 长度）

## 提到的概念
[[A]]、[[B]]

## 提到的公司
[[A]]、[[B]]

## 提到的人物
[[A]]

## 原文金句
> "..."
> ——出处
```

## 4. 双向链接规则

1. 链接目标 = wiki 页面文件名去后缀：`[[护城河]]`
2. 不允许自链接
3. 不在标题/引用/代码块中插入链接
4. 实体名按长度降序匹配（先长后短）
5. 同一实体单篇内最多链 1 次

## 5. 命名规则

- 文件名 = 页面标题（中文允许）
- 信件命名沿用 raw：`1986 巴菲特致股东信.md`
- 访谈命名沿用 raw

## 6. 脚本入口

| 脚本 | 用途 |
|---|---|
| `code/convert_existing.py` | 概念/公司/人物本地转换 |
| `code/fix_headings.py` | 启发式补 `##` |
| `code/fix_headings2.py` | 白名单补 `##` |
| `code/fix_paragraphs.py` | 长段落切分 |
| `code/update_index.py` | 重生 index.md |
| `code/ingest.py` | LLM 摄取访谈/信件 |
| `code/smoke_test.py` | 端到端冒烟自检 |
