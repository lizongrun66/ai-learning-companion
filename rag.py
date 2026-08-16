"""RAG 最小骨架：教材 → 切分 → 向量化 → 检索 → 条件化回答（带引用溯源）

链路（W5 学习重点）：
① 教材按章节切分 chunk
② 每块经 Ollama embedding 模型转向量，存内存向量库
③ 提问转向量 → 余弦相似度检索 top-k
④ 检索片段(带来源) + 学情画像 + 问题 → LLM 回答（第一句标注「据教材第X节」）
"""
import sys
sys.path.insert(0, "w1_min_loop")
import numpy as np
import requests

from data_model import Student, Question, KnowledgePoint, record_answer, get_mastery

OLLAMA = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"   # 需先 ollama pull nomic-embed-text
CHAT_MODEL = "qwen2.5vl:7b"
TEXTBOOK = "data/textbook_physics.md"
K = 3


def embed(text: str) -> list[float]:
    r = requests.post(f"{OLLAMA}/api/embeddings",
                      json={"model": EMBED_MODEL, "prompt": text}, timeout=60)
    r.raise_for_status()
    return r.json()["embedding"]


def load_chunks(path=TEXTBOOK) -> list[str]:
    """按 '## ' 章节切分教材。"""
    chunks, current = [], []
    for line in open(path, encoding="utf-8"):
        if line.startswith("## "):
            if current:
                chunks.append("".join(current))
            current = [line]
        else:
            current.append(line)
    if current:
        chunks.append("".join(current))
    return chunks


def build_index(chunks) -> list[dict]:
    """向量化所有 chunk（内存向量库；真实系统用 FAISS/Chroma）。"""
    return [{"text": c, "vec": embed(c)} for c in chunks]


def retrieve(query: str, index, k=K):
    qv = np.array(embed(query))
    scored = []
    for entry in index:
        v = np.array(entry["vec"])
        sim = float(qv @ v / (np.linalg.norm(qv) * np.linalg.norm(v) + 1e-9))
        scored.append((sim, entry["text"]))
    scored.sort(key=lambda x: -x[0])
    return scored[:k]


def _source(text: str) -> str:
    """从 chunk 首行提取来源（如 '第1节 什么是力的分解'）。"""
    for line in text.splitlines():
        if line.startswith("#"):
            return line.lstrip("# ").strip()
    return "教材"


def rag_answer(question: str, student: Student, index) -> str:
    # ① 检索，把来源随片段传下去（LLM 不会自己推断出处）
    hits = retrieve(question, index)
    context = "\n\n".join(f"[来源：{_source(text)}]\n{text}" for _, text in hits)

    # ② 学情画像（复用 data_model）
    profile_lines = []
    for kp_id, history in student.kp_history.items():
        profile_lines.append(f"- 知识点{kp_id}：答题{len(history)}次，"
                             f"掌握度={get_mastery(student, kp_id):.2f}")
    profile = "\n".join(profile_lines) if profile_lines else "（暂无答题记录）"

    system = f"""你是物理学习陪伴助教。学生提问时，严格基于下面提供的【教材片段】作答。
====学生学情====
学生：{student.name}
{profile}
====教材片段====
{context}
====引用示例（严格遵守）====
当引用第1节内容时，回答开头写：「据教材第1节，力的分解是……」
====规则====
1. 回答必须基于教材片段内容，不得编造片段外的知识点；
2. 回答第一句必须标注引用来源，格式：「据教材第X节，……」（X 按片段的【来源】，不能编）；
3. 结合学情：若学生在该知识点薄弱，先铺垫再讲；
4. 不要输出 Markdown 大段格式，自然口语教学。"""
    r = requests.post(f"{OLLAMA}/v1/chat/completions",
                      json={"model": CHAT_MODEL,
                            "messages": [{"role": "system", "content": system},
                                         {"role": "user", "content": question}],
                            "temperature": 0.5, "stream": False}, timeout=90)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


if __name__ == "__main__":
    print("① 切分教材...")
    chunks = load_chunks()
    print(f"   → {len(chunks)} 个 chunk")
    print("② 向量化建索引...")
    index = build_index(chunks)
    print("   → 索引完成（内存向量库）")

    kp = KnowledgePoint(101, "力的分解")
    q = Question(2001, "力的分解基础题", [kp])
    xiaoming = Student(1, "小明")
    record_answer(xiaoming, q, 0)

    q2 = "什么是力的分解？为什么要正交分解？"
    print(f"\n提问: {q2}")
    print(f"检索到 top{K}:")
    for sim, text in retrieve(q2, index):
        print(f"   [{sim:.3f}] {text.strip().splitlines()[0]}")
    print("\n助教回答:\n")
    print(rag_answer(q2, xiaoming, index))
