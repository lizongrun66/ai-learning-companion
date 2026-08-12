from data_model import Student, Question, KnowledgePoint, record_answer, get_mastery
from llm_qa import ask_learning_companion

def build_scene():
    # 初始化知识点与习题
    kp_force_decomp = KnowledgePoint(kp_id=101, name="力的分解")
    q1 = Question(q_id=2001, title="力的分解基础题", knowledge_points=[kp_force_decomp])
    q2 = Question(q_id=2002, title="力的分解正交分解题", knowledge_points=[kp_force_decomp])
    q3 = Question(q_id=2003, title="力的分解斜面应用题", knowledge_points=[kp_force_decomp])

    # 学生对象
    xiaoming = Student(student_id=1, name="小明")
    # 知识点名称 → id 映射（传入ask_learning_companion）
    kp_name_map = {"力的分解": 101}
    return xiaoming, kp_force_decomp, [q1, q2, q3], kp_name_map


if __name__ == "__main__":
    student_xm, target_kp, questions, kp_mapping = build_scene()
    q1, q2, q3 = questions
    user_query = "什么是力的分解？"
    related_kp_names = ["力的分解"]

    print("==================== 阶段1：小明答错1题 ====================")
    record_answer(student_xm, q1, correct=0)
    mastery_1 = get_mastery(student_xm, target_kp.kp_id)
    print(f"【当前掌握度】{mastery_1:.2f}")
    reply1 = ask_learning_companion(
        user_question=user_query,
        student=student_xm,
        kp_names = related_kp_names
    )
    print(f"小明提问：{user_query}")
    print(f"助教回答：\n{reply1}\n")

    print("==================== 阶段2：小明连续答对2题 ====================")
    record_answer(student_xm, q2, correct=1)
    record_answer(student_xm, q3, correct=1)
    mastery_2 = get_mastery(student_xm, target_kp.kp_id)
    print(f"【当前掌握度】{mastery_2:.2f}")
    reply2 = ask_learning_companion(
        user_question=user_query,
        student=student_xm,
        kp_names = related_kp_names
    )
    print(f"小明再次提问：{user_query}")
    print(f"助教回答：\n{reply2}\n")

