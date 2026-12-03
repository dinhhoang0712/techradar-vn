# Hồ sơ nghiên cứu TechRadar VN

## Bản luận văn và slide đã tổng hợp

- [Báo cáo tổng hợp Markdown](FINAL_THESIS_REPORT.md)
- [Báo cáo PDF](FINAL_THESIS_REPORT.pdf)
- [Bản HTML in được](FINAL_THESIS_REPORT.html)
- [Nội dung slide](PRESENTATION_FINAL.md)
- Deck PowerPoint: `TechRadar_Hybrid_Graph_RAG_Presentation.pptx`
- [Demo localhost và ảnh chụp](15-live-demo-and-evidence.md)
- [Root cause và sửa lỗi gán nhãn clustering](16-clustering-label-failure-and-fix.md)

## Bắt đầu tại đây

Đọc [00-final-research-report.md](00-final-research-report.md) để xem báo cáo tổng hợp về mục tiêu, kiến trúc, data engineering, Knowledge Graph, Graph RAG, AI/ML, đánh giá thực nghiệm, runtime và kế hoạch nghiên cứu.

## Báo cáo chuyên đề

| Tệp | Nội dung |
|---|---|
| [01-project-overview.md](01-project-overview.md) | Mục tiêu, module và công nghệ |
| [02-system-architecture.md](02-system-architecture.md) | Kiến trúc service và deployment |
| [03-data-engineering.md](03-data-engineering.md) | Nguồn dữ liệu, ETL và storage |
| [04-knowledge-graph.md](04-knowledge-graph.md) | Graph schema, entity resolution và enrichment |
| [05-hybrid-graph-rag.md](05-hybrid-graph-rag.md) | Selector, retrieval, reranker, prompt và generation |
| [06-ai-ml-analysis.md](06-ai-ml-analysis.md) | NLP, embeddings và clustering |
| [07-backend-frontend.md](07-backend-frontend.md) | API, backend, frontend và user journey |
| [08-testing-and-runtime-audit.md](08-testing-and-runtime-audit.md) | Build, test và vận hành |
| [09-experimental-evaluation.md](09-experimental-evaluation.md) | Artifact thực nghiệm và giới hạn metric |
| [10-optimization-and-research-gaps.md](10-optimization-and-research-gaps.md) | Bài toán tối ưu và thiết kế nghiên cứu |
| [11-technical-evidence-index.md](11-technical-evidence-index.md) | Bảng claim-to-source/config/runtime |
| [12-runtime-findings.md](12-runtime-findings.md) | Lần kiểm tra runtime trước rebuild, lưu làm lịch sử |
| [13-rebuild-runtime-addendum.md](13-rebuild-runtime-addendum.md) | Kết quả build/start và runtime mới nhất |
| [14-runtime-fixes-addendum.md](14-runtime-fixes-addendum.md) | Sửa hai lỗi runtime, kết quả dedup và retrain |
| [15-live-demo-and-evidence.md](15-live-demo-and-evidence.md) | Ảnh localhost, truy vấn runtime và phân tích evidence |
| [16-clustering-label-failure-and-fix.md](16-clustering-label-failure-and-fix.md) | Root cause model Groq lỗi và phục hồi labels |

## Tiến độ khảo sát

- [RESEARCH_PROGRESS.md](RESEARCH_PROGRESS.md): reverse engineering source theo các phase.
- [runtime/RUNTIME_RESEARCH_PROGRESS.md](runtime/RUNTIME_RESEARCH_PROGRESS.md): kiểm kê Docker và cập nhật runtime.

## Cách diễn giải

Các tài liệu phân biệt code/config, artifact lịch sử, kết quả runtime và thực nghiệm. Một endpoint healthy chỉ xác nhận tín hiệu health tại thời điểm gọi. Các chỉ số local proxy không được gọi là RAGAS, và một lần chạy clustering không chứng minh chất lượng tổng quát. Runtime startup jobs có thể ghi PostgreSQL, Neo4j, MinIO, Kafka hoặc vector store theo cấu hình.
