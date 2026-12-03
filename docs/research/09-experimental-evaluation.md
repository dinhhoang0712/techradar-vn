# 09 — Thực nghiệm và đánh giá

## RAG local ablation đã lưu

Các artifact trong `services/ai-rag-core/mlflow.db` được handoff audit trước đó đọc ở chế độ chỉ đọc. Bốn run `local` ngày **24-07-2026**, mỗi run 13 query:

| Biến thể | Faithfulness proxy | Relevancy proxy | Có câu trả lời | Latency trung bình |
|---|---:|---:|---:|---:|
| Baseline | 0.4769 | 0.8929 | 12/13 | 7,086 ms |
| Selector | 0.4210 | 0.8993 | 13/13 | 8,883 ms |
| Expansion | 0.4348 | 0.8966 | 12/13 | 13,928 ms |
| Full | 0.5487 | 0.9087 | 12/13 | 15,725 ms |

Đây là kết quả đã lưu, không được tạo lại trong audit. `evaluate_rag.py` định nghĩa local faithfulness bằng word overlap và answer relevancy bằng cosine similarity giữa embeddings. Do đó không gọi đây là RAGAS Faithfulness/Answer Relevancy. Chỉ 13 câu, chưa thấy lặp nhiều lần hoặc phân tích khoảng tin cậy; ground truth trong script cũng có ghi chú cần domain review.

## RAGAS mode

Script có mode RAGAS dùng LLM judge/embedding và hỗ trợ các metric, nhưng artifact bốn run nêu trên không có RAGAS scores. Eval online mặc định tắt (`eval_enabled=False`). Không có cơ sở để nói RAGAS đã chứng minh chất lượng hiện tại.

## Clustering experiments

Artifact `tfidf_kmeans_baseline_report.md` ghi offline/title-only experiment trên snapshot `2026-05-13`, N=40 sau noise filter. KMeans best trong grid có Silhouette 0.1715 (k=20); champion HDBSCAN được ghi 0.4035 Silhouette, 0.2477 DBCV, noise 0.317. Hai cấu hình khác algorithm và feature space, nên so sánh là gợi ý ban đầu, không phải thí nghiệm kiểm soát feature đơn lẻ. `RELATED_TO` có 2 cạnh sau filtering và 0 cặp đánh giá được cho cả hai model.

MLflow clustering store từng có 538 run records (521 finished, 17 failed); run `best` được handoff ghi nhận ngày 18-07-2026: HDBSCAN, 4 clusters, noise 0.3171, Silhouette 0.4035, DB 0.8114, CH 19.5595, DBCV 0.2477. Đây là artifact lịch sử, không phải runtime mới.

## Hạn chế và yêu cầu cho báo cáo học thuật

- Tăng số câu hỏi có phân tầng intent/độ khó và có ground truth đã được duyệt.
- Đo retrieval metrics riêng, không chỉ chấm answer.
- Lặp lại run, báo variance và lưu phiên bản corpus/model/config.
- So sánh RAG variants với cùng corpus, prompt, LLM và điều kiện máy.
- Với clustering, tăng số technology và nhãn/edge kiểm định; ablation đã có nhưng chưa chạy trong lượt audit.
- Tránh diễn giải tương quan metric nội tại thành giá trị cho người dùng.
