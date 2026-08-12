import matplotlib.pyplot as plt
import numpy as np
import os
from data_model import Student, Question, KnowledgePoint, record_answer, get_mastery

# 无界面后端，防止Windows弹窗阻塞
plt.switch_backend("Agg")
# 中文渲染
plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False


def build_sample_dataset():
    """构造样本数据集：3知识点、2学生，答题对错区分明显，掌握度拉开差距"""
    # 1. 创建知识点（带上kp_id）
    kp1 = KnowledgePoint(kp_id=1, name="力的分解")
    kp2 = KnowledgePoint(kp_id=2, name="正交分解")
    kp3 = KnowledgePoint(kp_id=3, name="动量守恒")
    kp_list = [kp1, kp2, kp3]

    # 2. 创建题目，每题绑定对应单个知识点
    q1 = Question(q_id=101, title="力的分解基础题", knowledge_points=[kp1])
    q2 = Question(q_id=102, title="力的分解进阶题", knowledge_points=[kp1])
    q3 = Question(q_id=103, title="正交分解计算题", knowledge_points=[kp2])
    q4 = Question(q_id=104, title="正交分解应用题", knowledge_points=[kp2])
    q5 = Question(q_id=105, title="动量守恒选择题", knowledge_points=[kp3])
    q6 = Question(q_id=106, title="动量守恒综合大题", knowledge_points=[kp3])

    # 3. 创建学生
    stu_a = Student(student_id=201, name="学生甲")
    stu_b = Student(student_id=202, name="学生乙")

    # =====================
    # 答题记录 correct=1正确 / 0错误，刻意制造梯度
    # =====================
    # 学生甲：力的分解优秀，正交分解中等，动量守恒薄弱
    record_answer(stu_a, q1, correct=1)
    record_answer(stu_a, q2, correct=1)
    record_answer(stu_a, q3, correct=1)
    record_answer(stu_a, q4, correct=0)
    record_answer(stu_a, q5, correct=0)
    record_answer(stu_a, q6, correct=0)

    # 学生乙：力的分解薄弱，正交分解很差，动量守恒优秀
    record_answer(stu_b, q1, correct=0)
    record_answer(stu_b, q2, correct=0)
    record_answer(stu_b, q3, correct=0)
    record_answer(stu_b, q4, correct=0)
    record_answer(stu_b, q5, correct=1)
    record_answer(stu_b, q6, correct=1)

    student_list = [stu_a, stu_b]
    return student_list, kp_list


def plot_mastery_heatmap():
    students, kps = build_sample_dataset()
    n_student = len(students)
    n_kp = len(kps)

    # 构建掌握度矩阵：行=知识点(Y轴)，列=学生(X轴)
    mastery_matrix = np.zeros((n_kp, n_student))
    for y_idx, kp in enumerate(kps):
        for x_idx, stu in enumerate(students):
            mastery_matrix[y_idx, x_idx] = get_mastery(stu, kp.kp_id)

    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    # RdYlGn: 红(0) - 黄(0.5) - 绿(1)
    im = ax.imshow(mastery_matrix, cmap="RdYlGn", vmin=0, vmax=1)

    # 坐标轴设置
    ax.set_xticks(np.arange(n_student))
    ax.set_xticklabels([s.name for s in students])
    ax.set_yticks(np.arange(n_kp))
    ax.set_yticklabels([kp.name for kp in kps])
    ax.set_xlabel("学生", fontsize=11)
    ax.set_ylabel("知识点", fontsize=11)
    ax.set_title("学生知识点掌握度热力图", fontsize=12)

    # 单元格内打印掌握度数值
    for y in range(n_kp):
        for x in range(n_student):
            val = mastery_matrix[y, x]
            ax.text(x, y, f"{val:.2f}", ha="center", va="center", color="black")

    # 右侧色条
    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("掌握度 (0 ~ 1)", fontsize=10)

    plt.tight_layout()

    # 当前脚本所在文件夹 (w1_min_loop)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(script_dir, "mastery_heatmap.png")

    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"✅ 热力图已输出：{output_path}")


if __name__ == "__main__":
    plot_mastery_heatmap()
