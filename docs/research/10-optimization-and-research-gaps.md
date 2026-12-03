# 10 — Tối ưu hóa và khoảng trống nghiên cứu

## Vấn đề nghiên cứu khả thi

| Hướng | Biến điều khiển | Mục tiêu/đo lường | Ràng buộc hiện tại |
|---|---|---|---|
| Retrieval quality | vector top-K, nhánh graph/SQL, query type | Recall@K, precision, answer faithfulness/relevancy | top-K chat hiện hard-code 5; ground truth cần duyệt |
| Strategy selector | rule/intent patterns, entity thresholds | chất lượng theo intent, branch hit rate, latency | selector rule-based; chưa có đánh giá coverage chuẩn |
| Graph expansion | depth, seed entities, limit | recall evidence, answer quality, graph-query latency | max hops 2, limit 100 theo config |
| Reranking | model/backend, threshold 0.40, top-K | NDCG/MRR hoặc precision@K, downstream answer score | cần relevance judgments; tăng compute |
| Context budget | số bài/độ dài passage/structured rows | answer quality và token usage | evidence đến từ nhiều nguồn, chưa có sweep budget được xác nhận |
| Latency/cost | concurrency, branch selection, model/provider | p50/p95 latency, timeout/error, token/cost nếu có | recorded local run chỉ 13 câu và chưa có token cost đáng tin |
| KG quality | alias, company resolution, edge evidence/freshness | entity/edge precision/recall, coverage, downstream retrieval | `USES` và tên công ty có rủi ro coverage/ambiguity |
| Clustering | feature blocks, HDBSCAN params, UMAP, filters | DBCV, silhouette, noise, stability, human usefulness | N nhỏ trong baseline offline, RELATED_TO ground truth thưa |

## Trạng thái

- **Đã triển khai:** các branch RAG, top-K hiện tại, depth/limit, rerank, MLflow evaluation/tracking, HDBSCAN tuning và feature ablation script.
- **Đã có thí nghiệm:** bốn local RAG runs và clustering artifacts/baseline nêu trong báo cáo 09.
- **Chưa chứng minh:** chất lượng RAGAS cải thiện, selector tối ưu, depth/Top-K tốt nhất, reranker nâng thứ hạng evidence, hay fusion clustering tổng quát tốt hơn.
- **Đề xuất:** chạy các thí nghiệm có kiểm soát, giữ cố định data/model/prompt; lặp lại và lưu config + metrics + failure cases.

## Thiết kế thực nghiệm ưu tiên

1. Tạo bộ câu hỏi theo intent (semantic, entity lookup, analytics, multi-hop, no-answer), duyệt ground truth và expected evidence.
2. Chạy vector-only, selector, selector+expansion, full rerank trên cùng snapshot. Tách retrieval scoring khỏi answer scoring.
3. Sweep top-K × expansion depth theo grid nhỏ đã định trước; đo Recall@K, RAGAS/faithfulness/relevancy, latency p50/p95 và token/cost nếu có.
4. Báo trade-off bằng Pareto frontier hoặc đặt ngưỡng chất lượng/latency do người dùng nghiên cứu xác định. Không tự chọn trọng số hay tuyên bố nghiệm tối ưu.
5. Chạy clustering leave-one-feature-group-out sẵn có trên snapshot production đại diện; đồng thời kiểm tra stability qua seed/snapshot và đánh giá thủ công nhãn cụm.

## Multi-objective framing

Có thể xem chất lượng là vector `(faithfulness, relevancy, retrieval recall)` cần tăng, còn `(latency, cost)` cần giảm. Một cấu hình Pareto trội nếu không kém ở mục tiêu nào và tốt hơn ít nhất một mục tiêu. Chỉ chọn điểm vận hành sau khi định nghĩa latency/cost constraints và chất lượng tối thiểu cho nghiên cứu; source không cung cấp trọng số chuẩn.

## Câu hỏi nghiên cứu

- Hybrid Graph RAG có vượt vector-only trên từng loại câu hỏi khi dùng cùng corpus?
- Selector có bỏ đúng nhánh không cần thiết mà vẫn giữ recall?
- Độ sâu expansion tác động ra sao đến evidence coverage và tail latency?
- Reranker có cải thiện thứ hạng evidence theo đánh giá người gán nhãn?
- Chất lượng/độ phủ graph ảnh hưởng retrieval và câu trả lời mức nào?
- Feature nào đóng góp ổn định cho cluster; cluster có hữu ích với người dùng hay chỉ tối ưu metric nội tại?
