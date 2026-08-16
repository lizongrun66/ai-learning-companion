"""ASSISTments 真实做题数据回放：真实学生作答 → 掌握度引擎 → 掌握度随时间的演化曲线。

关键映射（做中学重点）：
- ASSISTments skill_id  → 我们的 KnowledgePoint.kp_id（知识点）
- ASSISTments problem_id → 我们的 Question.q_id（一题对应一个技能）
- ASSISTments timestamp  → record_answer 的 ts（数据无真实时间戳，用合成时间）
"""
import pandas as pd
import matplotlib.pyplot as plt

import sys
sys.path.insert(0, "w1_min_loop")
from data_model import Student, KnowledgePoint, Question, record_answer, get_mastery

plt.switch_backend("Agg")
plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False

DATA = "data/sample.csv"
OUT = "w1_min_loop/mastery_evolution.png"

# 1. 读样本
df = pd.read_csv(DATA, encoding="utf-8")
df["timestamp"] = pd.to_datetime(df["timestamp"])

# 2. 映射：skill_id → kp；problem_id → question
kps = {}
for sid, name in df[["skill_id", "skill_name"]].drop_duplicates().values:
    kps[sid] = KnowledgePoint(kp_id=int(sid), name=str(name))
questions = {}
for pid, sid in df[["problem_id", "skill_id"]].drop_duplicates().values:
    questions[pid] = Question(q_id=int(pid), title=f"q{int(pid)}", knowledge_points=[kps[sid]])

# 3. 回放：按时间逐条作答，记录 (学生, 技能, 时间, 掌握度) 时间线
students, timeline = {}, []
for row in df.itertuples():
    uid = int(row.user_id)
    if uid not in students:
        students[uid] = Student(student_id=uid, name=f"学生{uid}")
    q = questions[row.problem_id]
    kp_id = int(q.knowledge_points[0].kp_id)
    record_answer(students[uid], q, int(row.correct), row.timestamp.timestamp())
    timeline.append((uid, kp_id, row.timestamp, get_mastery(students[uid], kp_id)))

# 4. 可视化：选一个学生，画他做过的前 3 个技能的掌握度演化
demo_uid = timeline[0][0]
n_ans = sum(1 for t in timeline if t[0] == demo_uid)
print(f"演示学生 {demo_uid}: {n_ans} 次作答")
skill_ids = []
for u, s, _, _ in timeline:
    if u == demo_uid and s not in skill_ids:
        skill_ids.append(s)
    if len(skill_ids) >= 3:
        break

plt.figure(figsize=(10, 4.5))
for sid in skill_ids:
    pts = sorted((t, m) for u, s, t, m in timeline if u == demo_uid and s == sid)
    x = [t for t, _ in pts]
    y = [m for _, m in pts]
    name = kps[sid].name if sid in kps else str(sid)
    plt.plot(x, y, marker="o", ms=2, label=f"{name} (skill {sid})")
plt.xlabel("时间"); plt.ylabel("掌握度"); plt.legend(fontsize=8)
plt.title(f"学生{demo_uid} 掌握度演化（ASSISTments 真实做题回放）")
plt.tight_layout()
plt.savefig(OUT, dpi=150)
print(f"✓ 演化图已保存: {OUT}")
