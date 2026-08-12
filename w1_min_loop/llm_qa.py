from typing import List

import requests

from data_model import Student, Question, KnowledgePoint, record_answer, get_mastery

# ========== LLM 调用部分 ==========

OLLAMA_CHAT_URL = "http://localhost:11434/v1/chat/completions"
MODEL_NAME = "qwen2.5vl:7b"


def _derive_trend(history: List[tuple[int, float]], mastery: float) -> str:
    """从作答历史派生趋势短语（感知「变化」，不只是状态）。

    规则（可调）：
    - 近3次全对 → 明显进步
    - 最近答对且之前错 → 在进步
    - 近3次全错 → 持续薄弱
    - 其余 → 对错交替，不稳定
    """
    if not history:
        return "无历史"
    seq = [c for c, _ in history]
    recent = seq[-3:]
    if all(x == 1 for x in recent):
        return "近几次连续答对，明显进步"
    if recent[-1] == 1 and sum(recent) >= len(recent) - 1:
        return "最近在答对，掌握度回升（在进步）"
    if all(x == 0 for x in recent):
        return "近几次连续答错，持续薄弱"
    return "对错交替，掌握度不稳定"


def ask_learning_companion(user_question: str, student: Student, kp_names: List[str]) -> str:
    """
    :param user_question: 用户学生问的问题文本
    :param student: Student 对象，从中读取学情（get_mastery派生掌握度）
    :param kp_names: 当前问题相关知识点名称列表
    :return: LLM返回回答文本
    """
    # 1. 组装学情上下文：遍历学生答过的知识点，派生掌握度 + 错误次数 + 趋势
    # TODO(W3): kp_names 与 kp_id 打通后，这里只取「当前问题相关」的知识点，避免无关噪声
    kp_context_lines = []
    for kp_id, history in student.kp_history.items():
        mastery = get_mastery(student, kp_id)
        wrong_count = sum(1 for c, _ in history if c == 0)
        total = len(history)
        trend = _derive_trend(history, mastery)
        kp_context_lines.append(
            f"- 知识点ID {kp_id}：答题{total}次，错误{wrong_count}次，当前掌握度={mastery:.2f}；趋势：{trend}"
        )

    student_profile = f"""学生姓名：{student.name}
学情信息：
{chr(10).join(kp_context_lines)}
相关题目知识点：{', '.join(kp_names)}

掌握度说明：0完全不会，1完全掌握，0.5代表未答题/中等水平。
你是个性化学习助教，回答问题的时候要结合该学生学情，称呼学生名字。
"""

    # system消息：角色设定 + 学情上下文
    system_prompt = f"""你是一位物理学习陪伴助教。
请参考下面学生学情，针对学生问题给出讲解，注意结合学生薄弱知识点。
====学生学情====
{student_profile}
====输出开头示例（严格遵守，数字按学情实际）====
- 当学情显示「答题3次、错误2次、掌握度0.33、趋势：对错交替，不稳定」时，回答开头：
  「小明，你之前在这错了2次，最近状态还不稳。我们先把知识点过一遍。」
- 当学情显示「答题3次、错误1次、掌握度0.68、趋势：最近在答对（在进步）」时，回答开头：
  「小明，你从之前不会到现在掌握度0.68，进步明显。我们直接看进阶内容。」
====规则====
1. 回答中可以称呼学生名字；
2. 先看学情里的「趋势」：如果在进步，第一句要点出进步并鼓励（如「从之前不会到现在X，进步明显」），
   然后按当前掌握度决定讲基础还是进阶；
3. 只有趋势「持续薄弱 / 不稳定」时，才用「你在这错了N次」的补救口吻；
4. 如果掌握度偏低，适当做铺垫，讲解要通俗；
5. 不要编造不存在的答题记录；
6. 不要输出Markdown大段格式，自然口语教学。
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_question},
    ]

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "temperature": 0.7,
        "stream": False,
    }

    resp = requests.post(OLLAMA_CHAT_URL, json=payload, timeout=60)
    resp.raise_for_status()
    result_json = resp.json()
    return result_json["choices"][0]["message"]["content"]


def demo():
    # 演示场景：小明，知识点【力的分解】，答错1次后连对2次
    kp_force_resolve = KnowledgePoint(kp_id=101, name="力的分解")
    q1 = Question(q_id=2001, title="力的分解基础题", knowledge_points=[kp_force_resolve])
    q2 = Question(q_id=2002, title="力的分解进阶题", knowledge_points=[kp_force_resolve])

    xiaoming = Student(student_id=1, name="小明")
    record_answer(xiaoming, q1, correct=0)
    record_answer(xiaoming, q2, correct=1)

    question_text = "什么是力的分解？请给我讲一讲。"
    related_kp = ["力的分解"]

    answer = ask_learning_companion(
        user_question=question_text,
        student=xiaoming,
        kp_names=related_kp,
    )
    print(f"【学生提问】{question_text}\n")
    print(f"【助教回答】\n{answer}")


if __name__ == "__main__":
    demo()
