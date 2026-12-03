# 06 — Phân tích AI/ML

## NLP và entity extraction

RAG query extractor kết hợp danh sách technology/job title và mẫu intent với model `NlpHust/ner-vietnamese-electra-base` cho ORG/LOC. Đây là inference khi truy vấn, không phải bằng chứng model được huấn luyện trong repository. Spring extraction path và alias cache xử lý dữ liệu ingestion; Gold còn có keyword matcher bổ sung technology.

## Embedding và reranking

- `intfloat/multilingual-e5-base` dùng để embed query/article; dimension cấu hình 768.
- `services/embedding-service/embedding_service.py` đọc Kafka và tạo vector E5.
- Chat retrieval hiện gọi Neo4j vector index `article_embedding_index`.
- Reranker cấu hình `woxpas-ai/bge-reranker-v2-m3-onnx`, backend ONNX; có lựa chọn CrossEncoder trong config.
- Cấu hình model/inference không tự chứng minh khả năng tải model, chất lượng tiếng Việt hay hiệu năng phần cứng tại runtime.

## Phân cụm công nghệ

Pipeline DVC gồm snapshot/extract, feature engineering, train/evaluate, labeling và writeback. Feature blocks gồm Node2Vec client-side, tên technology embedding E5, job TF-IDF, skill Jaccard và thống kê bài viết theo thời gian; UMAP giảm chiều theo config. HDBSCAN là cấu hình hiện tại, DBCV là metric chọn chính; grid/constraints được ghi trong `services/ml-clustering/params.yaml`. Có thêm DBSCAN/KMeans grids.

Model lifecycle dùng MLflow tracking/registry, labeling có provider LLM configurable, và writeback có `BELONGS_TO`/`NEAR_CLUSTER`. Đây là implementation code; không xác nhận pipeline vừa chạy trong môi trường này.

## Bằng chứng thực nghiệm phân cụm

Artifact báo cáo baseline offline/title-only trên snapshot 2026-05-13: 40 technology sau noise filtering. TF-IDF + KMeans đạt Silhouette 0.1715 ở k=20; champion graph+content fusion + HDBSCAN được ghi Silhouette 0.4035, DBCV 0.2477 và noise ratio 0.317. So sánh có giới hạn vì không gian feature/algorithm khác nhau; chỉ hai cạnh `RELATED_TO` sống sót và metric split không đánh giá được. Báo cáo yêu cầu chạy live với corpus lớn hơn trước khi kết luận chắc.

Standalone title classifier PhoBERT/evaluation tooling không được xác nhận là thành phần inference chính của sản phẩm trong các luồng được khảo sát. Cần xem riêng artifacts/checkpoints và consumer path trước khi gọi là model đang dùng.

## Trạng thái tổng quát

| Hạng mục | Kết luận |
|---|---|
| E5 inference | Implemented; end-to-end runtime chưa xác minh |
| Vietnamese NER | Model loading/inference code có; model training trong repo chưa được xác nhận |
| BGE reranker | Configured/integrated; quality/latency chưa được benchmark đáng tin cậy |
| Clustering | Pipeline/train/evaluate/writeback code và MLflow artifacts có |
| PhoBERT title classifier | Experiment/tooling; production integration chưa thấy bằng chứng |
| Graph Data Science | Clustering có Node2Vec client-side; không suy ra mọi graph feature dùng Neo4j GDS |
