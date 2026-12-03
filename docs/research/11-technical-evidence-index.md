# 11 — Chỉ mục bằng chứng kỹ thuật

Các kết luận trong bộ tài liệu là kết luận từ source/config hoặc artifact đã lưu. “Cao” chỉ mức trực tiếp của bằng chứng source; không có nghĩa hệ thống runtime đã được xác minh.

| Claim | Evidence file | Class/function | Loại bằng chứng | Tin cậy |
|---|---|---|---|---|
| Frontend proxy `/api/` sang Spring | `apps/web/nginx.conf` | `location /api/` | Cấu hình | Cao |
| SPA dùng API base `/api/v1` | `apps/web/src/utils/apiClient.ts` | `API_BASE_URL` | Source | Cao |
| Java backend dùng WebFlux | `apps/backend/pom.xml`, `WebFluxConfig.java` | Spring configuration | Dependency/config | Cao |
| Compose định nghĩa app/datastore dependencies | `docker-compose.yml` | services/healthchecks/profiles | Config hiện tại (file modified) | Cao |
| Chat API có JSON và SSE routes | `services/ai-rag-core/app/api/routes_chat.py` | `chat`, `chat_stream` | Source | Cao |
| Entity extraction được gọi một lần trước selector | `services/ai-rag-core/app/core/pipeline.py` | `answer` | Source | Cao |
| Selector dựa rule và luôn bật vector | `services/ai-rag-core/app/core/strategy_selector.py` | `select_strategy` | Source | Cao |
| Chat vector retrieval dùng Neo4j vector index | `services/ai-rag-core/app/core/retriever.py` | `vector_search` | Cypher/source | Cao |
| Chat vector call site hiện dùng top-K 5 | `services/ai-rag-core/app/core/pipeline.py` | `answer`, `_answer_legacy` | Source | Cao |
| Graph/SQL/expansion được chọn theo entity/intent | `services/ai-rag-core/app/core/pipeline.py`, `strategy_selector.py` | `answer`, `select_strategy` | Source | Cao |
| Expansion có giới hạn depth/limit | `services/ai-rag-core/app/config.py`, `retriever_graph_expand.py` | Settings, `expand_subgraph` | Config/source | Cao |
| Reranker lọc score dưới 0.40 | `services/ai-rag-core/app/core/reranker.py` | `RERANK_SCORE_THRESHOLD`, `rerank` | Source | Cao |
| Local evaluation dùng proxy metrics | `services/ai-rag-core/scripts/evaluate_rag.py` | `_word_overlap_faithfulness`, local scorer | Source | Cao |
| Có RAGAS evaluation mode riêng | `services/ai-rag-core/scripts/evaluate_rag.py`, `app/evaluation/ragas_scorer.py` | RAGAS scorer | Source | Cao |
| Eval online tắt mặc định | `services/ai-rag-core/app/config.py` | `eval_enabled` | Config | Cao |
| RAG run scores/latency là artifact lịch sử | `services/ai-rag-core/mlflow.db` | 4 local runs, 13 questions/run | MLflow SQLite đã đọc trước đó | Trung bình; exploratory |
| Bronze ghi gzip raw object và catalog | `data-platform/bronze/writer.py` | `run`, `_write_to_minio`, `_update_catalog` | Source | Cao |
| Silver nhận raw và extracted topics | `data-platform/silver/processor.py` | `TOPICS`, `_process_article` | Source | Cao |
| Conflict theo URL không update record cũ | `data-platform/silver/processor.py` | INSERT `ON CONFLICT ... DO NOTHING` | Source | Cao |
| Race raw/extracted là rủi ro có thể có | `data-platform/silver/processor.py` | topic list + insert semantics | Suy luận từ source | Trung bình; chưa runtime |
| Gold đồng bộ Silver sang Neo4j | `data-platform/gold/neo4j_article_sync.py`, `neo4j_job_sync.py` | `run` | Source | Cao |
| Enricher sinh derived edges/metrics | `data-platform/gold/neo4j_enricher.py` | `run`, Cypher constants | Source | Cao |
| Node2Vec và feature blocks có cấu hình | `services/ml-clustering/params.yaml` | `features` | Config | Cao |
| Clustering dùng HDBSCAN/DBCV và constraints | `services/ml-clustering/params.yaml` | `clustering.selection` | Config | Cao |
| Feature ablation script có leave-one-group-out | `services/ml-clustering/experiments/run_feature_ablation.py` | `DEFAULT_VARIANTS` | Experiment code (chưa chạy audit) | Cao |
| Baseline clustering là offline/title-only N=40 | `services/ml-clustering/experiments/tfidf_kmeans_baseline_report.md` | report sections 2–5 | Artifact/report | Cao về nội dung report; hạn chế nêu trong report |
| `RELATED_TO` ground truth thưa trong baseline | Cùng baseline report | counts/evaluation | Artifact/report | Cao trong snapshot cụ thể |
| Tests hiện diện nhưng không chạy trong audit | `apps/backend/src/test`, `services/*/tests`, `data-platform/tests` | nhiều test files | Repository inventory | Cao |
| Runtime chưa xác minh trong lượt audit ban đầu | Audit session | không chạy services/tests | Phạm vi thực hiện tại thời điểm đó | Cao |
| Không có container TechRadar chạy ở đầu lượt audit ban đầu ngày 2026-12-03 | Docker `desktop-linux`, `docker ps -a`, port listeners | container state | Runtime inspection tại thời điểm đó | Cao tại thời điểm kiểm tra |
| Exit 137 không chứng minh OOM | Docker inspect state | `OOMKilled=false`, finished timestamps | Runtime metadata | Cao |
| Clustering trả 503 do store rỗng sau MinIO artifact load failure | `techradar-clustering` logs + `services/ml-clustering/app/store.py`, `app/main.py` | `AppStore`, `/health` | Runtime log + source | Cao cho triệu chứng; nguyên nhân MinIO sâu hơn cần live verification |
| RAG provider trả 401 expired API key trong run 2026-11-29 | `techradar-rag` logs | LLM provider error | Runtime log | Cao cho lần chạy đó; không xác định credential hiện tại |
| `ai_request` insert xung đột constraint PostgreSQL | `V4__integrity_and_indexes.sql`, `PostgresActivityLogRepository.java`, `AiProxyRequestHandler.java`; `techradar-postgres` logs | `chk_activity_type`, `recordAiRequest` | Source + runtime log | Cao |
| Data Platform từng gặp Neo4j connection refused | `techradar-data-platform` logs ngày 2026-10-06 | Article Sync scheduler | Runtime log | Cao cho lần chạy đó, không đại diện lần chạy sau |
| Groq key mới được nạp vào RAG mà không đưa giá trị vào tài liệu | `.env` ignored + `docker-compose.yml` interpolation; container env kiểm tra bằng presence flag | `GROQ_API_KEY` | Local runtime configuration | Cao |
| Groq chat completion hoạt động sau đổi model | RAG internal route smoke request, 2026-12-03 | `/internal/ai/llm-summary` | Runtime HTTP 200, non-empty response | Cao cho request đơn lẻ |
| RAG và các dependency nền healthy trong lần audit trước rebuild | Docker health + `GET /health` | `techradar-rag`, Postgres, Neo4j, Redis | Runtime check lịch sử | Cao tại thời điểm kiểm tra |
| Các service ingestion và Spring chưa được khởi động trong lần audit trước rebuild | Docker Compose status | Spring API, crawler, Data Platform, ML clustering, embedding/Qdrant | Runtime scope lịch sử | Cao tại thời điểm kiểm tra |
| Tám application images build thành công ngày 2026-12-03 | Docker Compose build output | web, backend, crawler, embedding, qdrant-writer, RAG, clustering, data-platform | Build log | Cao |
| Web, Spring API, RAG, clustering, Qdrant, Prometheus, Grafana, Loki phản hồi GET 200 sau rebuild | HTTP GET probes | runtime addendum 13 | Runtime HTTP | Cao tại thời điểm kiểm tra |
| Clustering phục vụ tag `2026-07-25-0841` với 170 labels, 131 clustered, 39 noise, 26 clusters | `techradar-clustering` `/health` | `AppStore`, health route | Runtime HTTP + artifact | Cao cho thời điểm kiểm tra |
| Startup jobs chạy vì `RUN_JOBS_ON_START=true` | container env presence + data-platform logs | `main.py`, `scheduler.jobs` | Runtime config/log | Cao |
| ETL/sync/enrichment khởi động hoàn tất với 392, 815, 4,233 và các aggregate enricher đã ghi nhận | `techradar-data-platform` logs | `job_gold_pg_etl`, `job_neo4j_job_sync`, `job_neo4j_article_sync`, `job_neo4j_enricher` | Runtime job logs | Cao cho lượt chạy đó |
| Tech dedup thất bại với Groq JSON validation error | `techradar-data-platform` logs | `job_tech_dedup` | Runtime error | Cao cho lượt chạy đó |
| Clustering retrain dừng ở stage 03 do thiếu `FallbackAsyncAdaptedQueuePool` trong `sqlalchemy.pool`; runtime SQLAlchemy 2.1.9 | `techradar-clustering` logs, pipeline status, package version | `pipelines.stage_03_train` | Runtime exception | Cao cho lượt chạy đó |
| Kafka consumer groups đang hoạt động sau profile vector/data-platform startup | Kafka consumer groups list | broker metadata | Runtime read-only query | Cao tại thời điểm kiểm tra |
| RAG benchmark/chat inference và test suites chưa chạy trong lượt rebuild | Audit session | no benchmark/test/inference command | Phạm vi thực hiện | Cao |
| Snapshot `2026-12-03-1135` có 167 technology labels: 117 clustered, 50 noise, 12 membership clusters | `GET /health` + MinIO artifacts | `AppStore` | Runtime HTTP + artifact | Cao cho counts, không phải chất lượng labels |
| UI clusters rỗng do 12 labels là `UNLABELED`/`is_coherent=false`, không phải bug filter | `GET /clusters?is_coherent=true/false`, `cluster_labels.json`, Groq error trong `description` | `list_clusters`, `ClusterDashboard` | Runtime API + artifact + source | Cao |
| Root cause là Groq HTTP 404 cho `llama-3.3-70b-versatile` | MinIO `cluster_labels.json` | persisted per-cluster failure reason | Runtime artifact | Cao cho snapshot cụ thể |
| Sau relabel-only: 9 coherent LLM labels, 3 Mixed/Noise, 0 UNLABELED; UI hiện 9 thẻ | MinIO labels + Spring API filters + localhost screenshot | `GET /clusters`, `/clustering/clusters`, UI `/clusters` | Runtime artifact + HTTP + screenshot | Cao cho output; coherence chưa expert-validated |
| Model đã đổi sang `openai/gpt-oss-120b`; availability và JSON mode đã smoke-verified | Groq Models API + one JSON completion; config source | `params.yaml`, `LabelingParams`, `call_gemini` | Provider API + source | Cao tại thời điểm xác nhận |
| Full retrain thử tag `2026-12-03-1220` chưa được publish sau Docker Desktop backend mất route | Docker Desktop backend logs + pipeline timestamps/latest manifest | `routes_pipeline._run_pipeline` | Runtime log | Cao về mất kết nối và trạng thái publish; nguyên nhân sâu hơn chưa xác định |

## Quy ước trích dẫn

Đường dẫn là repo-relative và có thể tìm trực tiếp trong workspace. Khi trích dẫn số thực nghiệm, nêu ngày/run/snapshot, loại metric và hạn chế. Không dùng nội dung README làm bằng chứng duy nhất cho một implementation nếu source tương ứng có sẵn.
