# YZ-巴菲特知识库 · 架构

## 三层模型

1. **raw**：原始资料（中文目录，只读不改）
   - `巴菲特信汇总/`：concepts/49 + companies/61 + people/7 + letters/{partnership,berkshire,special}/98
   - `巴菲特访谈/`：26 篇

2. **wiki**：LLM 编译产物
   - 117 页本地转换（concepts / companies / people）
   - 124 页 API 摄取（letters / interviews）
   - 用 [[双向链接]] 编织图谱

3. **code/web**：前端 + AI 对话（B/C 阶段，本仓库不含）

## 数据流

```
raw/ ──convert_existing.py──▶ wiki/{concepts,companies,people}/
raw/ ──ingest.py (Claude API)─▶ wiki/{letters,interviews}/
wiki/ ──update_index.py──▶ wiki/index.md
```

## 当前阶段

A 阶段：知识库基础设施。
B/C 阶段（前端 + AI 对话）见 `需求.md`。
