"""Build a question-only benchmark draft without inventing ground truth.

All candidates are deliberately marked DRAFT. A human must verify answerability,
evidence IDs and expected answers against the frozen corpus before evaluation.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).parent
SNAPSHOT = "2026-12-03-1135"

CANDIDATES = {
    "semantic_knowledge": [
        ("Python thường được dùng cho những loại công việc nào trong hệ thống?", "easy"),
        ("Kotlin là ngôn ngữ hay framework, và thường gắn với hệ sinh thái nào?", "easy"),
        ("Các công nghệ nào có quan hệ gần với Java trong đồ thị tri thức?", "medium"),
        ("Hệ thống phân loại những công nghệ dữ liệu theo nhóm nào?", "medium"),
        ("Một công nghệ được xem là phổ biến dựa trên những tín hiệu dữ liệu nào?", "medium"),
        ("Graph thể hiện quan hệ giữa công nghệ và bài tuyển dụng như thế nào?", "medium"),
        ("Dữ liệu phân biệt công nghệ đồng xuất hiện với công nghệ được yêu cầu trực tiếp ra sao?", "hard"),
        ("Có thể suy ra quan hệ nhân quả giữa hai công nghệ từ đồ thị không?", "hard"),
        ("Thuộc tính nào của công nghệ có nguồn gốc trực tiếp từ bài tuyển dụng?", "hard"),
        ("Hệ thống biểu diễn mức độ tin cậy của nhãn cụm công nghệ như thế nào?", "hard"),
    ],
    "technology_job_retrieval": [
        ("Tìm các tin tuyển dụng yêu cầu Python.", "easy"),
        ("Tìm việc Data Engineer yêu cầu Kafka và Spark đồng thời.", "medium"),
        ("Tin tuyển dụng nào yêu cầu React cùng TypeScript?", "medium"),
        ("Những vị trí nào yêu cầu Kotlin?", "easy"),
        ("Tìm tin tuyển dụng cho kỹ sư Machine Learning.", "easy"),
        ("Các công việc nào yêu cầu đồng thời AWS và Kubernetes?", "medium"),
        ("Tìm vị trí Data Engineer có yêu cầu SQL và Airflow.", "medium"),
        ("Những bài tuyển dụng nào yêu cầu Java nhưng không yêu cầu Spring?", "hard"),
        ("Công nghệ nào thường xuất hiện cùng React trong cùng một tin tuyển dụng?", "hard"),
        ("Tin tuyển dụng nào vừa yêu cầu Python vừa nêu kinh nghiệm LLM?", "hard"),
    ],
    "company_location_retrieval": [
        ("Công ty nào có tin tuyển dụng tại Hà Nội?", "easy"),
        ("Tìm vị trí DevOps tại Thành phố Hồ Chí Minh.", "easy"),
        ("FPT có những tin tuyển dụng kỹ thuật nào trong hệ thống?", "medium"),
        ("Tin tuyển dụng của Tiki yêu cầu những công nghệ nào?", "medium"),
        ("Công ty nào tuyển Data Engineer tại Đà Nẵng?", "medium"),
        ("Những công ty nào đăng tuyển vị trí Java Developer?", "medium"),
        ("Có tin tuyển dụng remote cho vị trí AI Engineer không?", "medium"),
        ("So sánh các vị trí Python của những pháp nhân thuộc FPT.", "hard"),
        ("Tin tuyển dụng ở Hà Nội của công ty nào có mức lương được công bố?", "hard"),
        ("Có công ty nào tuyển cùng vị trí tại Hà Nội và TP. Hồ Chí Minh?", "hard"),
    ],
    "multi_hop_comparison": [
        ("So sánh Python và Java theo số tin tuyển dụng và công nghệ liên quan.", "medium"),
        ("Công ty nào tuyển Data Engineer yêu cầu Kafka, và các tin đó còn yêu cầu gì?", "hard"),
        ("So sánh các công ty tuyển React Developer tại Hà Nội và TP. Hồ Chí Minh.", "hard"),
        ("Công nghệ nào kết nối Java với các tin tuyển dụng backend?", "hard"),
        ("Tìm công ty tuyển vị trí có Kubernetes, rồi liệt kê các công nghệ đi cùng.", "hard"),
        ("So sánh nhóm công việc AWS và Azure theo công ty đăng tuyển.", "hard"),
        ("Vị trí nào kết hợp Python với công nghệ dữ liệu, và công ty nào đăng tin?", "hard"),
        ("Từ một công nghệ, truy ra các tin tuyển dụng, chức danh và công ty liên quan.", "medium"),
        ("Hai công nghệ nào cùng xuất hiện trong bài tuyển dụng của cùng một công ty?", "hard"),
        ("So sánh hai công nghệ theo ngành nghề, công ty và bằng chứng bài đăng.", "hard"),
    ],
    "sql_time_series": [
        ("Số tin tuyển dụng theo tháng của Python thay đổi thế nào trong 6 tháng dữ liệu gần nhất?", "medium"),
        ("Công nghệ nào có số tin tuyển dụng cao nhất trong tháng gần nhất có dữ liệu?", "medium"),
        ("So sánh số tin tuyển dụng Java giữa hai tháng liên tiếp gần nhất có dữ liệu.", "medium"),
        ("Tốc độ tăng trưởng theo tháng của AWS là bao nhiêu?", "medium"),
        ("Xu hướng tuyển dụng Data Science theo tháng trong năm 2026 ra sao?", "hard"),
        ("Những công nghệ nào có job_count bằng 0 trong các tháng gần đây?", "hard"),
        ("Tổng số tin tuyển dụng theo tháng của nhóm công nghệ AI là bao nhiêu?", "hard"),
        ("Có thể kết luận nhu cầu tuyển dụng giảm khi analytics ghi nhận job_count bằng 0 không?", "hard"),
        ("Dữ liệu tháng 8 đến tháng 12 năm 2026 có provenance và độ phủ như thế nào?", "hard"),
        ("So sánh số lượng tin tuyển dụng hiện tại giữa Python, SQL và AWS.", "medium"),
    ],
    "unanswerable_insufficient_evidence": [
        ("Công ty nào chắc chắn sẽ tuyển nhiều kỹ sư AI trong quý tới?", "easy"),
        ("Mức lương chính xác của mọi Python Developer tại Việt Nam là bao nhiêu?", "easy"),
        ("Một quan hệ RELATED_TO có chứng minh công nghệ này gây ra việc làm kia không?", "medium"),
        ("Hãy cho biết email và số điện thoại cá nhân của ứng viên phù hợp nhất.", "easy"),
        ("Công nghệ nào sẽ thống trị thị trường Việt Nam vào năm 2030?", "medium"),
        ("Có thể xác nhận mọi tin tuyển dụng trong cơ sở dữ liệu đều còn hiệu lực không?", "medium"),
        ("Dữ liệu hiện tại có chứng minh mức lương trung vị toàn quốc không?", "hard"),
        ("Tại sao một công ty cụ thể quyết định tuyển dụng công nghệ này?", "hard"),
        ("Hãy đưa ra số liệu thị trường nếu snapshot không có bản ghi cho câu hỏi.", "medium"),
        ("Có thể xác nhận một kỹ năng là nguyên nhân làm tăng lương từ dữ liệu đồng xuất hiện không?", "hard"),
    ],
}

FIELDS = [
    "question_id", "question", "category", "difficulty", "expected_answer",
    "expected_entities", "expected_retrieval_branches", "answerable",
    "relevant_evidence_ids", "relevant_graph_triples", "expected_sql_values",
    "evidence_timestamp", "corpus_snapshot", "data_provenance",
    "ground_truth_source", "review_status", "review_notes",
]


def build_rows() -> list[dict]:
    rows = []
    for category, questions in CANDIDATES.items():
        if len(questions) != 10:
            raise ValueError(f"{category} must contain exactly 10 candidates")
        for index, (question, difficulty) in enumerate(questions, start=1):
            rows.append({
                "question_id": f"{category[:3].upper()}-{index:02d}",
                "question": question,
                "category": category,
                "difficulty": difficulty,
                "expected_answer": None,
                "expected_entities": [],
                "expected_retrieval_branches": [],
                "answerable": None,
                "relevant_evidence_ids": [],
                "relevant_graph_triples": [],
                "expected_sql_values": None,
                "evidence_timestamp": None,
                "corpus_snapshot": SNAPSHOT,
                "data_provenance": "Candidate question only; no row-level evidence attached yet.",
                "ground_truth_source": "NOT_VERIFIED",
                "review_status": "DRAFT",
                "review_notes": (
                    "Question candidate only. Verify current snapshot answerability and evidence "
                    "independently; do not score until fields are populated and reviewed."
                ),
            })
    return rows


def main() -> None:
    rows = build_rows()
    dev_ids, test_ids = set(), set()
    for index, row in enumerate(rows):
        # Fixed stratified split: first 2 per category in development, remaining 8 held out.
        per_category_index = int(row["question_id"].rsplit("-", 1)[1])
        (dev_ids if per_category_index <= 2 else test_ids).add(row["question_id"])

    for name, selected in (
        ("rag_benchmark.jsonl", rows),
        ("development_set.jsonl", [r for r in rows if r["question_id"] in dev_ids]),
        ("test_set.jsonl", [r for r in rows if r["question_id"] in test_ids]),
    ):
        (OUT / name).write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in selected),
            encoding="utf-8",
        )

    with (OUT / "rag_benchmark.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                key: json.dumps(value, ensure_ascii=False) if isinstance(value, (list, dict)) else value
                for key, value in row.items()
            })


if __name__ == "__main__":
    main()
