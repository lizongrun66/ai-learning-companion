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
    student_id:int
    question: Question
    correct_answer:str
    timestamp: float =field(default_factory=time.time)

@dataclass
class Student:
    student_id: int
    name: str
    kp_history: Dict[int,List[tuple[int,float]]]= field(default_factory=dict)
    # 增加：缓存计算得到的掌握度
    kp_mastery:Dict[int,float] = field(default_factory=dict)


def update_mastery(student:Student,question:Question,correct:int)->float:
    now = time.time()
    all_kp_mastery =[]
    recency_decay=0.95

    for kp in question.knowledge_points:
        kpid =kp.kp_id
        if kpid not in student.kp_history:
            student.kp_history[kpid]=[]
        student.kp_history[kpid].append((correct,now))
        history = student.kp_history[kpid]

        weighted_sum =0.0
        weight_total = 0.0
        for idx,(ans_correct,_t) in enumerate(history):
            weight = recency_decay ** (len(history) -1 -idx)
            weighted_sum += ans_correct * weight
            weight_total += weight

        current_mastery = weighted_sum / weight_total if weight_total > 0 else 0.5
        student.kp_mastery[kpid] = current_mastery
        all_kp_mastery.append(current_mastery)

    avg_mastery = sum(all_kp_mastery) / len(all_kp_mastery) if all_kp_mastery else 0.5
    return avg_mastery
