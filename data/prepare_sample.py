"""从 ASSISTments 2009-2010 (as.csv) 提取干净小样本。

列：user_id, problem_id, skill_id, skill_name, correct, timestamp
- 取活动量 top 6 学生 + 出现≥20次的技能
- ASSISTments 无真实时间戳 → 用 order_id 近似顺序，合成时间戳（每次作答间隔 8 小时）
"""
import datetime
import pandas as pd

SRC = "data/as.csv"
DST = "data/sample.csv"
COLS = ["order_id", "user_id", "problem_id", "skill_id", "skill_name", "correct"]

df = pd.read_csv(SRC, usecols=COLS, encoding="latin-1")
users = df["user_id"].value_counts().head(6).index
df = df[df["user_id"].isin(users)]
skills = df["skill_id"].value_counts()
df = df[df["skill_id"].isin(skills[skills >= 20].index)]
df = df.sort_values(["user_id", "order_id"])

# 合成时间戳：每个学生从 2026-09-01 开始，每次作答 +8 小时
BASE = datetime.datetime(2026, 1, 1)
rows = []
for uid, g in df.groupby("user_id", sort=False):
    g = g.reset_index(drop=True)
    ts = [BASE + datetime.timedelta(hours=1 * i) for i in range(len(g))]
    rows.append(g.assign(timestamp=ts))
out = pd.concat(rows)[["user_id", "problem_id", "skill_id", "skill_name", "correct", "timestamp"]]
out.to_csv(DST, index=False)
print(f"样本: {len(out)} 行, {out['user_id'].nunique()} 学生, {out['skill_id'].nunique()} 技能")
print(out.groupby("skill_name").size().sort_values(ascending=False).head(8))
