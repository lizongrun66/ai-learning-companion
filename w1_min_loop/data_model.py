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

FORGET_DECAY_PER_DAY = 0.7


def record_answer(student, question, correct, ts=None):
    now = ts if ts is not None else time.time()
    for kp in question.knowledge_points:
        student.kp_history.setdefault(kp.kp_id, []).append((correct, now))

def get_mastery(student: Student, kpid: int) -> float:
    """时间衰减掌握度（遗忘曲线）：权重 = 0.7 ** 距今天数。错得越久权重越低。"""
    history = student.kp_history.get(kpid, [])
    if not history:
        return 0.5
    now = time.time()
    weighted_sum = 0.0
    weight_total = 0.0
    for correct, ts in history:
        days = max(0.0, (now - ts) / 86400.0)
        weight = FORGET_DECAY_PER_DAY ** days
        weighted_sum += correct * weight
        weight_total += weight
    return weighted_sum / weight_total


def avg_mastery(student: Student, question: Question) -> float:
    """一道题所有知识点的平均掌握度（演示用）。"""
    masteries = [get_mastery(student, kp.kp_id) for kp in question.knowledge_points]
    return sum(masteries) / len(masteries) if masteries else 0.5
