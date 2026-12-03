# TechRadar VN — Báo cáo nghiên cứu Hybrid Graph RAG

## Slide 1 — Đề tài

**Phân tích xu hướng công nghệ và thị trường tuyển dụng IT Việt Nam bằng Hybrid Graph RAG**

Vector Search · Knowledge Graph · Reranking · LLM Grounding

Nhóm: … · Môn học: Giới thiệu Trí tuệ nhân tạo · 03/12/2026

## Slide 2 — Bài toán

- Dữ liệu tuyển dụng và tin công nghệ phân tán, không đồng nhất, thay đổi theo thời gian.
- Tìm kiếm từ khóa không trả lời tốt câu hỏi liên hệ nhiều thực thể.
- LLM thuần có thể trả lời trôi chảy nhưng thiếu dữ liệu thực tế/cập nhật.
- Câu hỏi nghiên cứu: phối hợp vector, graph và analytics như thế nào để tăng bằng chứng phù hợp mà vẫn kiểm soát nhiễu và độ trễ?

## Slide 3 — Mục tiêu và phạm vi

- Xây dựng/kiểm toán hệ thống phân tích công nghệ và việc làm IT Việt Nam.
- Trọng tâm: pipeline Hybrid Graph RAG đã hiện thực trong source.
- Đánh giá riêng: khả năng chạy, chất lượng evidence, grounding, latency.
- Không tuyên bố hiệu quả tổng quát nếu chưa có benchmark kiểm soát.

## Slide 4 — Kiến trúc hệ thống

![Sơ đồ kiến trúc tổng thể](../images/architecture.png)

React → Spring WebFlux → FastAPI RAG → Neo4j/PostgreSQL/LLM. Data platform đồng bộ dữ liệu qua Kafka, MinIO, PostgreSQL và Neo4j. Qdrant là pipeline vector tách biệt, không phải vector store chat mặc định.

## Slide 5 — Luồng dữ liệu

- Bronze: dữ liệu thô/object và catalog.
- Silver: chuẩn hóa, trích xuất, lưu dữ liệu xử lý.
- Gold: analytics, đồng bộ graph, làm giàu thực thể/quan hệ.
- Chất lượng retrieval phụ thuộc trực tiếp độ mới, độ phủ và chuẩn hóa upstream.

## Slide 6 — Mô hình Knowledge Graph

- Thực thể tiêu biểu: Technology, Article, Job, Company, Skill, Location.
- Quan hệ dùng cho mention, requirement, employer, usage và liên hệ công nghệ.
- Graph vừa hỗ trợ truy vấn có cấu trúc vừa mở rộng ngữ cảnh multi-hop.
- Số node/edge không thay thế đánh giá độ đúng entity/relationship.

## Slide 7 — Vì sao Hybrid RAG?

| Kỹ thuật | Vai trò | Điểm yếu cần bù |
|---|---|---|
| Vector | Tìm ngữ nghĩa nội dung | Khó suy luận quan hệ chính xác |
| Graph | Truy vấn thực thể và quan hệ | Phụ thuộc coverage/độ đúng graph |
| SQL analytics | Đếm và tổng hợp theo thời gian | Chỉ hữu ích nếu dữ liệu đủ và đúng |
| Reranker | Sắp lại candidates theo query | Thêm latency, không sửa evidence thiếu |

## Slide 8 — Pipeline truy vấn

Query → entity extraction → rule selector → retrieval song song → graph expansion có giới hạn → rerank từng loại → context/prompt → LLM → answer + sources/metadata.

Vector luôn bật. Graph/expansion/SQL được chọn theo tín hiệu entity và intent. `asyncio.gather` chạy các nhánh đã chọn đồng thời.

## Slide 9 — Thành phần AI cụ thể

- Embedding: multilingual E5, vector index chat trong Neo4j.
- Entity extraction: alias/dictionary/pattern và Vietnamese NER ORG/LOC.
- Reranking: BGE reranker ONNX; top-K cấu hình 5, ngưỡng score 0.40.
- LLM: provider/model lấy từ config; output phụ thuộc context, prompt và provider.
- Có source list, chưa có kiểm chứng tự động claim-level cho mọi phát biểu.

## Slide 10 — Graph Explorer localhost

![Graph Explorer](assets/runtime-graph-explorer.png)

Ảnh runtime ngày 03/12/2026; giao diện hiển thị 151 node ở chế độ mặc định.

## Slide 11 — Demo chat Hybrid RAG

![Phiên chat React và Vue](assets/runtime-chat-hybrid-rag.png)

Truy vấn thật trả ba bài viết nguồn. Đáp án nêu giới hạn evidence, nhưng cũng có suy luận nghề nghiệp vượt quá dữ liệu. Đây là ví dụ để thảo luận grounding, không lấy câu trả lời làm sự thật chuẩn.

## Slide 12 — Ví dụ thiếu dữ liệu và abstention

Hỏi “Nhu cầu tuyển dụng Python thay đổi thế nào trong sáu tháng gần đây?”

- Runtime trả HTTP 200, `analytics_count=0`.
- Mô hình nói không có chuỗi thống kê để xác định tăng/giảm.
- Bài viết công nghệ không tương đương dữ liệu job posting theo tháng.
- Một ca đúng không chứng minh abstention đáng tin cậy trong mọi câu hỏi.

## Slide 13 — Bằng chứng clustering runtime

![Clustering snapshot runtime](assets/clustering-runtime.svg)

Snapshot `2026-12-03-1135`: 117/167 công nghệ trong 12 cụm; 50 noise. Đây là phân bố serving, không phải điểm chất lượng clustering.

## Slide 14 — Root cause và khắc phục clustering

- Health có 12 membership cluster nhưng `cluster_labels.json` cả 12 là `UNLABELED`, `confidence=0`, `is_coherent=false`.
- Artifact lưu Groq 404 cho model `llama-3.3-70b-versatile`; UI lọc `is_coherent=true`, nên danh sách trống.
- Đổi model sang `openai/gpt-oss-120b`; xác nhận model active và JSON response.
- Chạy labeling-only trên snapshot hiện hành, publish MinIO/cache và nạp lại API.
- Không đổi cluster membership; snapshot thử full retrain chưa được publish sau Docker engine outage.

## Slide 15 — UI phân cụm sau sửa

![Giao diện phân cụm localhost sau sửa](assets/runtime-clustering.png)

API trả 9 nhãn tự động `is_coherent=true`, 3 Mixed/Noise và 0 `UNLABELED`. Đây là phán đoán LLM, chưa được chuyên gia xác nhận.

## Slide 16 — Kết quả ablation RAG đã lưu

![Biểu đồ RAG ablation](assets/ablation-metrics.svg)

Artifact 24/07/2026, 13 query mỗi biến thể. Full: faithfulness proxy 0,5487; relevancy proxy 0,9087; latency TB 15,725 giây. Proxy metric không phải RAGAS; mẫu nhỏ, chưa đủ kiểm soát.

## Slide 17 — Giới hạn và threat to validity

- Bộ query nhỏ; ground truth chưa được chuyên gia duyệt đủ.
- Chưa kiểm soát lặp, CI, cache, phiên bản corpus/model và prompt.
- Graph expansion có thể thêm quan hệ nhiễu.
- Latency và chi phí tăng theo số nhánh/candidate/context.
- Source citations chưa chứng minh từng claim được support.

## Slide 18 — Thiết kế đánh giá tiếp theo

- Query phân tầng: lookup, multi-hop, analytics, comparison, out-of-scope.
- Paired ablation: vector-only → vector+graph → +SQL → +expansion → +reranker.
- Metrics: Recall@K, MRR/nDCG, context precision/recall, claim-level faithfulness, abstention, p50/p95 latency, token/cost.
- Ít nhất ba lần chạy; bootstrap confidence intervals; chấm mù hai người và adjudication.

## Slide 19 — Kết luận

- Hệ thống đã có pipeline Hybrid Graph RAG tích hợp và demo localhost hoạt động.
- Demo cho thấy hệ thống vừa truy xuất được nguồn vừa có thể suy diễn quá evidence.
- Artifact cũ chỉ cho tín hiệu thăm dò; chưa kết luận Hybrid RAG tốt hơn phổ quát.
- Hướng ưu tiên: nâng chất lượng graph/evidence, đo claim grounding và chạy paired evaluation có kiểm soát.

## Slide 20 — Tài liệu tham khảo

- Lewis et al. (2020), Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.
- Karpukhin et al. (2020), Dense Passage Retrieval for Open-Domain Question Answering.
- Khattab & Zaharia (2020), ColBERT.
- Edge et al. (2024), From Local to Global: A Graph RAG Approach.
- Es et al. (2023), RAGAS.
- Campello et al. (2013), Density-Based Clustering Based on Hierarchical Density Estimates.

## Slide 21 — Q&A

**Câu hỏi thảo luận:** Với một câu hỏi về “xu hướng”, cần điều kiện dữ liệu và kiểm định nào trước khi LLM được phép kết luận tăng hoặc giảm?
