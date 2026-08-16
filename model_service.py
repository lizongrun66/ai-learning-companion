"""模型服务：封装掌握度引擎 + RAG，暴露 HTTP API（混合架构的 Python 侧）。

混合架构：Java Spring Boot(业务后端) ──HTTP──▶ 本服务(AI 引擎)
运行: python model_service.py   (默认 http://127.0.0.1:8000)

端点:
  GET  /health                    健康检查 + 模型信息
  GET  /api/students              学生列表
  GET  /api/students/{sid}/mastery 学生的知识点掌握度
  POST /api/students/{sid}/record  记录一次作答 {kp_id, correct}
  POST /api/answer                 RAG 条件化回答 {student_id, question, kp_names}
"""
import sys
sys.path.insert(0, "w1_min_loop")

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from data_model import Student, KnowledgePoint, Question, record_answer, get_mastery
import rag

app = FastAPI(title="AI 学习伴侣 - 模型服务")

# 启动时建 RAG 索引（教材向量化，一次建好）
rag_index = rag.build_index(rag.load_chunks())

# 种子学生：小明，4 个知识点，掌握度拉开（供热力图展示）
students: dict[int, Student] = {}
_kp_defs = [
    KnowledgePoint(101, "力的分解"),
    KnowledgePoint(102, "正交分解"),
    KnowledgePoint(103, "动量守恒"),
    KnowledgePoint(104, "浮力"),
]
kp_defs: dict[int, str] = {kp.kp_id: kp.name for kp in _kp_defs}
_xm = Student(1, "小明")
record_answer(_xm, Question(2001, "q1", [_kp_defs[0]]), 0)              # 力的分解 0.0
record_answer(_xm, Question(2002, "q2", [_kp_defs[1]]), 1)              # 正交分解 1.0
record_answer(_xm, Question(2002, "q2", [_kp_defs[1]]), 0)              # 正交分解 0.5
record_answer(_xm, Question(2003, "q3", [_kp_defs[2]]), 1)              # 动量守恒 1.0
record_answer(_xm, Question(2003, "q3", [_kp_defs[2]]), 1)              # 动量守恒 1.0
record_answer(_xm, Question(2004, "q4", [_kp_defs[3]]), 0)              # 浮力 0.0
record_answer(_xm, Question(2004, "q4", [_kp_defs[3]]), 1)              # 浮力 0.5
students[1] = _xm


class AnswerReq(BaseModel):
    student_id: int = 1
    question: str
    kp_names: list[str] = ["力的分解"]


class RecordReq(BaseModel):
    kp_id: int
    correct: int  # 0/1


@app.get("/health")
def health():
    return {"status": "ok", "chat_model": rag.CHAT_MODEL, "chunks": len(rag_index)}


@app.get("/api/students")
def list_students():
    return [{"id": sid, "name": s.name} for sid, s in students.items()]


@app.get("/api/students/{sid}/mastery")
def get_student_mastery(sid: int):
    s = students.get(sid)
    if not s:
        raise HTTPException(404, f"学生 {sid} 不存在")
    mastery_list = [
        {"kp_id": kpid, "name": kp_defs.get(kpid, f"kp{kpid}"),
         "mastery": round(get_mastery(s, kpid), 3)}
        for kpid in s.kp_history
    ]
    return {"student": s.name, "mastery": mastery_list}


@app.post("/api/students/{sid}/record")
def record_student_answer(sid: int, body: RecordReq):
    s = students.get(sid)
    if not s:
        raise HTTPException(404, f"学生 {sid} 不存在")
    kp = KnowledgePoint(body.kp_id, f"kp{body.kp_id}")
    record_answer(s, Question(body.kp_id, f"q{body.kp_id}", [kp]), body.correct)
    return {"mastery": round(get_mastery(s, body.kp_id), 3)}


@app.post("/api/answer")
def rag_answer(body: AnswerReq):
    s = students.get(body.student_id)
    if not s:
        raise HTTPException(404, f"学生 {body.student_id} 不存在")
    text = rag.rag_answer(body.question, s, rag_index)
    return {"student": s.name, "answer": text}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
