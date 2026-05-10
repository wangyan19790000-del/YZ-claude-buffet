# YZ-巴菲特知识库

> 基于 Karpathy LLM Wiki 模式，把巴菲特 70 年公开材料预编译为 Obsidian 兼容的结构化 Markdown 知识图谱。

## 快速开始

```bash
cd D:/claudecodeprogram/buffet
pip install -r code/requirements.txt

# 阶段 1：本地转换 117 页（无 API 费用）
python code/convert_existing.py --category all
python code/fix_headings.py
python code/fix_headings2.py
python code/fix_paragraphs.py
python code/update_index.py

# 阶段 2：访谈小量验证（5 篇）
python code/ingest.py --dir 巴菲特访谈 --limit 5

# 阶段 3：访谈全量
python code/ingest.py --dir 巴菲特访谈

# 阶段 4：信件小量验证
python code/ingest.py --dir 巴菲特信汇总/letters --limit 5

# 阶段 5：信件全量
python code/ingest.py --dir 巴菲特信汇总/letters

# 阶段 6：重建索引
python code/update_index.py
```

## 目录

- `巴菲特信汇总/` `巴菲特访谈/`：raw 原始资料（中文，只读）
- `wiki/`：LLM 编译产物（241 页 markdown，[[双链]] 图谱）
- `code/`：8 个 Python 脚本
- `docs/`：spec 与 plan
- `.env`：API key（不提交）

## 免责声明

LLM 摘要不构成投资建议。原文见 `wiki/<page>.md` 的 frontmatter `source` 字段。
