# 🧑‍🎓 AI 学习伴侣（AI Learning Companion）

> **不是答疑 AI，是持续感知学情的陪伴者。**

市面答疑 AI 的本质是 `query → answer`（无状态，问完就忘）。本系统的分界线是：

```
答疑 AI：   query → answer
学习伴侣：  query + 学情画像 → answer + 行动建议
```

## 核心差异化（三机制）

1. **学情画像（遗忘曲线）**：每个知识点按真实时间的遗忘曲线计算掌握度——错得越久权重越低。基于 25,054 条真实做题数据（ASSISTments）回放验证。
2. **趋势感知**：系统感知学生在进步还是退步，回答随之变化——同一个问题，学生从 0.0 练到 0.68 后，回答从「你在这错了1次」变成「你进步明显，看进阶内容」。
3. **RAG 溯源**：回答基于教材内容，第一句标注出处（「据教材第1节」）——不靠 LLM 记忆编。

## 架构（混合架构）

```
浏览器 ──▶ Vue 3 看板 (:5173)
              │ /api (Vite 代理)
              ▼
         Java Spring Boot (:8080)   ← 业务后端
              │ /api (HTTP)
              ▼
         Python 模型服务 (:8000)    ← AI 引擎（遗忘曲线 + RAG）
              │
              ▼
         Ollama (qwen2.5vl + nomic-embed-text) + 教材语料
```

## 功能演示

- **掌握度热力图**：学生各知识点掌握度实时可视化（红=未掌握 → 绿=掌握）
- **RAG 对话**：向学习伴侣提问，回答带教材出处 + 结合学情
- **持续感知**：学生每做一题，掌握度实时更新，回答随之改变

## 技术栈

| 层 | 技术 |
|---|---|
| 前端 | Vue 3 + Vite |
| 后端 | Java 17 + Spring Boot 3 |
| 模型服务 | Python + FastAPI |
| LLM | Ollama（qwen2.5vl）+ nomic-embed-text |
| 数据 | ASSISTments 2009-2010（25,054 条清洗样本）|

## 快速开始

```bash
# 1. 启动 Python 模型服务 (:8000)
python model_service.py

# 2. 启动 Java 后端 (:8080)
cd backend && java -jar target/backend-0.0.1-SNAPSHOT.jar

# 3. 启动 Vue 看板 (:5173)
cd frontend && npm run dev

# 浏览器打开 http://localhost:5173
```

前置：Ollama 已装 `qwen2.5vl:7b` 和 `nomic-embed-text`；Maven 构建 backend。

## 项目结构

```
├── w1_min_loop/          # 核心引擎：数据模型 + 掌握度（遗忘曲线）+ LLM 条件化答疑
├── rag.py                # RAG：教材切分 → 向量检索 → 带溯源回答
├── data/                 # ASSISTments 样本 + 教材语料（CSV 不入库）
├── model_service.py      # Python 模型服务（FastAPI）
├── backend/              # Java Spring Boot 后端（代理 Python）
└── frontend/             # Vue 3 学情看板
```

## 开发历程

完整开发故事线见 git 历史：w1 数据模型 → w2 趋势感知 → w3 遗忘曲线+真实数据 → w5 RAG 溯源 → w7 混合架构 → w8 Vue 看板。错误日志 M1-M11 记录了每个踩坑（博客素材）。

## License

MIT
