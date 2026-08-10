from dataclasses import dataclass, field
from typing import List, Dict
import time

@dataclass
class KnowledgePoint:
    kp_id: int
    name: str

@dataclass
class Question:
    q_id: int
    title: str
    knowledge_points: List[KnowledgePoint] = field(default_factory=list)

@dataclass
class AnswerRecord:
    student_id: int
    question: Question
    correct_answer: str
    timestamp: float = field(default_factory=time.time)

@dataclass
class Student:
    student_id: int
    name: str
    kp_history: Dict[int, List[tuple[int, float]]] = field(default_factory=dict)
    # 单一事实来源：kp_history 是唯一真相。掌握度不再缓存，从 kp_history 派生。

RECENCY_DECAY = 0.95


def record_answer(student: Student, question: Question, correct: int) -> None:
    """记录一次作答。只写 kp_history —— 这是唯一的写入口。"""
    now = time.time()
    for kp in question.knowledge_points:
        kpid = kp.kp_id
        student.kp_history.setdefault(kpid, []).append((correct, now))


def get_mastery(student: Student, kpid: int) -> float:
    """从 kp_history 派生掌握度：加权正确率 + recency 衰减。

    为什么是纯函数：同样的 kp_history 永远算出同样的结果——
    没有缓存可以过期，没有状态会不一致。
    """
    history = student.kp_history.get(kpid, [])
    if not history:
        return 0.5  # 没做过 = 中立掌握度
    weighted_sum = 0.0
    weight_total = 0.0
    for idx, (ans_correct, _t) in enumerate(history):
        weight = RECENCY_DECAY ** (len(history) - 1 - idx)
        weighted_sum += ans_correct * weight
        weight_total += weight
    return weighted_sum / weight_total


def avg_mastery(student: Student, question: Question) -> float:
    """一道题所有知识点的平均掌握度（演示用）。"""
    masteries = [get_mastery(student, kp.kp_id) for kp in question.knowledge_points]
    return sum(masteries) / len(masteries) if masteries else 0.5
