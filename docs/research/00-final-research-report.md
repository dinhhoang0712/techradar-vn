# Báo cáo nghiên cứu kỹ thuật: TechRadar VN

**Tên đề tài:** Phân tích xu hướng công nghệ và thị trường việc làm IT tại Việt Nam bằng đồ thị tri thức, truy xuất tăng cường và học máy  
**Phiên bản báo cáo:** 1.0  
**Ngày khảo sát source và runtime:** 03-12-2026 (Asia/Ho_Chi_Minh)  
**Phạm vi:** mã nguồn trong workspace, cấu hình Docker Compose, artifact thí nghiệm có sẵn và runtime sau khi build/khởi động lại.

## Tóm tắt

TechRadar VN là ứng dụng phân tích công nghệ và tuyển dụng IT kết hợp các chức năng sản phẩm thông thường với một số pipeline dữ liệu và AI. Kiến trúc triển khai có frontend React, backend Java Spring WebFlux, dịch vụ Python cho Graph RAG và clustering, PostgreSQL, Neo4j, Kafka, Redis, MinIO và các profile tùy chọn cho Qdrant cùng observability.

Điểm kỹ thuật đáng chú ý là chat RAG dùng Neo4j cho cả vector retrieval và graph traversal, có truy vấn phân tích PostgreSQL, chọn nhánh bằng luật, hợp nhất evidence, reranking rồi gọi LLM. Khung RAG nền tảng kết hợp bộ nhớ tham số của mô hình với kho tri thức ngoài [1]. Trong báo cáo này, “hybrid” mô tả việc phối hợp retriever theo luật trong pipeline TechRadar, không phải một mô hình selector được huấn luyện. Qdrant là pipeline vector riêng qua Kafka, không phải vector store mặc định của chat.

Build các image ứng dụng thành công và các service mặc định cùng profile vector/observability đã được khởi chạy. Các GET kiểm tra xác nhận web, Spring API, RAG, clustering, Qdrant, Prometheus, Grafana và Loki phản hồi. Sau khi sửa lỗi và retrain ngày 03-12-2026, clustering phục vụ snapshot MinIO `2026-12-03-1135`, với 167 technology có nhãn, 117 thuộc 12 cụm và 50 noise. Snapshot `2026-07-25-0841` là trạng thái serving lịch sử trước lần retrain mới.

Runtime có giới hạn đáng kể: lần khởi động ban đầu với `RUN_JOBS_ON_START=true` đã chạy các job đồng bộ/ETL, embedding trigger và retrain. Tech dedup và retrain ban đầu thất bại, sau đó đã được sửa và chạy lại thành công theo kết quả ở mục 9.1. Các thao tác khởi động đó đã ghi dữ liệu; chi tiết và phạm vi được lưu trong phụ lục runtime. Trong chính lượt rebuild, không chạy benchmark RAG, test suite hoặc crawler. Ở giai đoạn lập báo cáo ngày 03-12-2026, đã gửi hai truy vấn inference qua UI để thu bằng chứng demo; kết quả và giới hạn được ghi riêng tại [15-live-demo-and-evidence.md](15-live-demo-and-evidence.md).

Kết luận nghiên cứu phù hợp nhất là xem hệ thống như một nền tảng tích hợp nhiều kỹ thuật, sau đó đánh giá thực nghiệm từng khâu riêng biệt. Bằng chứng hiện có hỗ trợ mô tả kiến trúc và một số kết quả clustering/RAG mang tính thăm dò; chưa đủ để khẳng định chất lượng sản phẩm, độ tin cậy khoa học của câu trả lời hoặc ưu thế tổng quát của Hybrid Graph RAG.

## 1. Bối cảnh, mục tiêu và câu hỏi nghiên cứu

Hệ thống hướng tới việc thu thập tin công nghệ và tuyển dụng, chuẩn hóa dữ liệu, xây dựng các liên kết thực thể, phân tích xu hướng, khám phá quan hệ và trả lời câu hỏi tự nhiên. Người dùng mục tiêu gồm kỹ sư phần mềm, nhà tuyển dụng và người ra quyết định về công nghệ/nhân lực.

Các mục tiêu AI có thể kiểm chứng trong source gồm:

1. Truy xuất nội dung liên quan đến câu hỏi từ vector index của Neo4j.
2. Dùng entity để truy vấn các quan hệ trong Knowledge Graph.
3. Truy vấn thống kê xu hướng trong PostgreSQL khi intent và thực thể phù hợp.
4. Xếp hạng lại evidence và tạo câu trả lời qua LLM.
5. Phân nhóm technology trên feature được trích xuất từ graph, text và tên chuẩn hóa.

Các câu hỏi nghiên cứu khả thi:

- Hybrid retrieval có cải thiện recall/evidence coverage so với vector-only khi giữ nguyên corpus và mô hình không?
- Graph expansion depth ảnh hưởng thế nào đến chất lượng context và p95 latency?
- Reranker thay đổi thứ hạng evidence và chất lượng câu trả lời đến mức nào?
- Rule-based selector có chọn được nhánh phù hợp với từng loại intent không?
- Chất lượng entity resolution và độ phủ quan hệ ảnh hưởng thế nào tới graph retrieval?
- Feature group nào đóng góp ổn định vào chất lượng clustering khi kiểm soát snapshot, thuật toán và random seed?

Đây là câu hỏi đề xuất. Kết quả runtime hoặc metric nội bộ sẵn có không tự trả lời được các câu hỏi trên.

## 2. Phương pháp khảo sát và quy ước bằng chứng

Khảo sát lần theo entry point, route/controller, service, repository/client, lệnh Cypher/SQL, cấu hình, Dockerfile, test và artifact đánh giá. Báo cáo tách bốn lớp bằng chứng:

- **Source/config:** chứng minh code hoặc cấu hình tồn tại.
- **Artifact:** chứng minh kết quả đã được ghi từ một lần chạy trước.
- **Runtime:** chứng minh thành phần phản hồi tại thời điểm đo.
- **Experiment:** chứng minh một quy trình đánh giá với dataset/metric cụ thể đã được chạy.

Không suy ra trạng thái đang chạy chỉ từ Compose, và không xem unit test là kiểm chứng end-to-end. Runtime snapshot trong tài liệu là ảnh chụp tại ngày khảo sát, không phải cam kết SLA. Tệp `.env`, credential và dữ liệu cá nhân không được đưa vào báo cáo.

Các tài liệu chuyên đề, sơ đồ và chỉ mục source:

- [01 — Tổng quan dự án](01-project-overview.md)
- [02 — Kiến trúc hệ thống](02-system-architecture.md)
- [03 — Data engineering](03-data-engineering.md)
- [04 — Knowledge Graph](04-knowledge-graph.md)
- [05 — Hybrid Graph RAG](05-hybrid-graph-rag.md)
- [06 — AI/ML](06-ai-ml-analysis.md)
- [07 — Backend và frontend](07-backend-frontend.md)
- [08 — Kiểm thử và runtime](08-testing-and-runtime-audit.md)
- [09 — Thực nghiệm và đánh giá](09-experimental-evaluation.md)
- [10 — Tối ưu hóa và khoảng trống nghiên cứu](10-optimization-and-research-gaps.md)
- [11 — Chỉ mục bằng chứng kỹ thuật](11-technical-evidence-index.md)
- [12 — Phát hiện runtime trước lượt rebuild](12-runtime-findings.md)
- [13 — Phụ lục runtime sau lượt rebuild](13-rebuild-runtime-addendum.md)

## 3. Cấu trúc và kiến trúc

```mermaid
flowchart LR
    U[Người dùng] --> W[React SPA / Nginx]
    W --> B[Spring WebFlux API]
    B --> R[FastAPI Graph RAG]
    B --> C[FastAPI ML Clustering]
    R --> N[(Neo4j: graph + vector index)]
    R --> P[(PostgreSQL: analytics, app data)]
    C --> M[(MinIO: tagged artifacts)]
    C --> N
    K[Kafka] --> DP[Data Platform: Bronze / Silver / Gold]
    DP --> M
    DP --> P
    DP --> N
    K --> E[Embedding consumer]
    E --> Q[(Qdrant)]
    K --> QW[Qdrant writer]
    QW --> Q
    B --> Redis[(Redis)]
    DP --> Redis
    OBS[Prometheus / Loki / Grafana] -. quan sát .-> B
    OBS -. quan sát .-> R
```

Sơ đồ thể hiện kiến trúc có trong source/config; các mũi tên không đồng nghĩa mọi chức năng đều được xác minh end-to-end. Cụ thể, RAG chat dùng Neo4j vector index; Qdrant nằm trong pipeline riêng. Spring đóng vai trò API trung tâm cho web và proxy đến dịch vụ AI. Data-platform chạy consumer Kafka, scheduler, ETL và đồng bộ graph.

| Module | Vai trò | Bằng chứng triển khai |
|---|---|---|
| `apps/web` | React/TypeScript SPA, gọi API qua Nginx | `apps/web/src`, `apps/web/nginx.conf` |
| `apps/backend` | Spring Boot 3.4, WebFlux, xác thực, nghiệp vụ, API gateway | `apps/backend/pom.xml`, `src/main/java/...` |
| `services/ai-rag-core` | FastAPI, retrieval, prompt, LLM, memory và evaluation | `app/api/routes_chat.py`, `app/core/pipeline.py` |
| `services/ml-clustering` | Snapshot, feature, training, labeling, API và writeback | `pipelines/stage_01_extract.py` đến `stage_05_writeback.py` |
| `data-platform` | Kafka consumers, Bronze/Silver/Gold, scheduler và sync | `main.py`, `bronze/`, `silver/`, `gold/`, `scheduler/` |
| `services/crawler` | Thu thập và phát dữ liệu Kafka | `docker-compose.yml`, crawler source; profile `crawl` |
| `embedding-service`, `qdrant-writer` | Vector pipeline độc lập cho Qdrant | Compose profile `vector` và consumer source |
| `infrastructure` | Metrics/logging tập trung | Compose profile `observability` |

## 4. Data engineering và mô hình lưu trữ

Data path có thể mô tả theo:

```text
Crawler/API producer
  → Kafka raw_* topics
  → Bronze: object JSON gzip trên MinIO + catalog
  → Silver: extraction/chuẩn hóa và PostgreSQL
  → Gold: analytics, đồng bộ Article/Job/Technology sang Neo4j,
          enrich quan hệ và thuộc tính
  → RAG / dashboard / clustering
```

Bronze writer và Silver processor là Kafka consumers trong `data-platform/main.py`; Gold được lịch hóa trong `scheduler/scheduler.py`. Các ETL/graph sync quan trọng nằm trong `data-platform/gold/neo4j_article_sync.py`, `neo4j_job_sync.py`, `pg_etl.py` và `neo4j_enricher.py`. PostgreSQL migrations do Spring/Flyway sở hữu; Python services đọc/ghi các bảng theo vai trò được mô tả trong `apps/backend/src/main/resources/db/README.md`.

Medallion là mô hình áp dụng trong source, nhưng mỗi bảng không nhất thiết là một tầng vật lý độc lập. MinIO lưu Bronze objects và artifacts clustering; PostgreSQL lưu application data, processed catalogs, run records và analytics; Neo4j lưu graph; Redis phục vụ cache, trạng thái và pub/sub; Qdrant lưu vectors trong profile riêng.

Các rủi ro dữ liệu chính:

- Sự đồng bộ giữa consumer topics `raw_*` và `extracted_*` yêu cầu thứ tự/định danh nhất quán.
- Silver xử lý URL conflict theo cách không cập nhật bản ghi cũ (`ON CONFLICT ... DO NOTHING`), có nguy cơ dữ liệu cũ không được làm mới.
- Graph quality phụ thuộc entity normalization, alias map, constraints và nguồn upstream.
- Artifact clustering phải được publish theo đúng tag, bucket/prefix và 3 tệp bắt buộc.

Runtime thực tế trong lần rebuild ghi nhận data-platform đồng bộ 4.233 article, 815 job và ETL 392 dòng analytics; enricher cập nhật 4.094 `COMPANY_USES_TECH`, 9.799 `RELATED_TO`, 400 mention/trend rows và 395 category values. Đây là log kết quả của startup job ngày 03-12-2026, không phải thống kê đầy đủ toàn corpus hay đánh giá chất lượng.

## 5. Knowledge Graph và entity processing

Graph schema trong source bao gồm các thực thể như `Article`, `Job`, `Company`, `Technology`, `Skill`, `Location` cùng nhiều kiểu cạnh phục vụ mention, requirement, employer, usage và liên hệ công nghệ. Ràng buộc unique được khai báo trong `data-platform/common/neo4j_schema.py`. Graph ingestion/sync sử dụng Cypher `MERGE`; enrichment tạo hoặc cập nhật các cạnh/thuộc tính dẫn xuất.

Entity processing hiện kết hợp dictionary/alias, pattern matching và model NER được cấu hình trong AI service. Tên technology được chuẩn hóa/resolve qua alias và xử lý dedup; không nên mô tả toàn bộ quy trình là PhoBERT hay deep-learning NER nếu không có model call cụ thể ở stage đó. Trước khi khẳng định graph hoàn chỉnh cần đo:

- node/edge counts theo label/type;
- số node thiếu key properties;
- tỷ lệ job liên kết Technology/Company/Location;
- duplicate name/ID trước và sau constraints;
- độ liên thông, degree distribution và coverage vector;
- tỷ lệ thực thể trong corpus được map vào ontology.

Knowledge Graph hỗ trợ cả truy vấn nghiệp vụ lẫn graph traversal. PageRank/Louvain tồn tại ở module analytics riêng; không đồng nghĩa mọi chat query gọi GDS. Chi tiết schema và phân tích entity resolution nằm trong [04-knowledge-graph.md](04-knowledge-graph.md).

## 6. Hybrid Graph RAG

Pipeline chat nằm trong `services/ai-rag-core/app/core/pipeline.py`; route trong `app/api/routes_chat.py`; backend proxy tại feature chat trong Spring. GraphRAG của Edge et al. xây dựng graph từ tài liệu và community summaries để hỗ trợ câu hỏi tổng quát trên corpus [2]. TechRadar có sẵn Knowledge Graph có cấu trúc và dùng retrieval traversal theo query; hai thiết kế cùng dùng graph nhưng không đồng nhất về indexing, community summarization hay mục tiêu query. Trình tự của TechRadar:

1. Nhận query JSON hoặc luồng SSE.
2. Trích technology/title/company/location từ query.
3. Rule-based selector chọn branch. Vector được bật mặc định; graph, SQL analytics và expansion phụ thuộc entity/intent.
4. Chạy các retrieval branch được chọn; vector search truy cập Neo4j vector index, graph search dùng Cypher và analytics branch truy vấn PostgreSQL.
5. Mở rộng subgraph trong giới hạn depth/size, hợp nhất evidence.
6. Reranker xếp hạng candidate; context/prompt builder tạo messages, có thể bổ sung history và user context.
7. Provider LLM sinh câu trả lời; response gồm nội dung và metadata/source.

| Thành phần | Cơ chế hiện có | Giới hạn bằng chứng |
|---|---|---|
| Query/entity | Dictionary, pattern và NER | Chưa có precision/recall entity độc lập |
| Strategy selector | Luật theo entity/intent | Không phải ML classifier; chưa benchmark selection accuracy |
| Vector search | Neo4j vector index, top-K cấu hình tại call site | Chưa có benchmark retrieval recall mới |
| Graph search | Cypher theo entity và quan hệ | Phụ thuộc độ phủ/độ chính xác graph |
| SQL analytics | PostgreSQL aggregates theo intent | Cần kiểm định schema, freshness và mẫu số thống kê |
| Expansion | Subgraph depth/limit có cấu hình | Tăng context và latency; chưa tối ưu thực nghiệm |
| Reranker | BGE reranker, ngưỡng score trong source | Chưa có ablation độc lập trên bộ test duyệt |
| Generation | Provider/model lấy từ config | Prompt không chứng minh hallucination được kiểm soát |
| Evidence | Sources/metadata trả về | Chưa chứng minh citation được gắn và xác minh ở mức từng claim |

`asyncio.gather` cho phép các nhánh retrieval được chọn chạy đồng thời. Nếu selector bị tắt, code có legacy path dùng làm baseline. Qdrant không thay thế Neo4j trong chat mặc định. Phân tích chi tiết từng call site và giới hạn xem [05-hybrid-graph-rag.md](05-hybrid-graph-rag.md).

## 7. AI, NLP và clustering

AI service cấu hình E5 embeddings, BGE reranker ONNX, Vietnamese NER và một LLM provider. Đây là inference components; không tìm thấy bằng chứng đủ để tuyên bố các transformer model được fine-tune riêng cho TechRadar trong pipeline hiện có. Cần phân biệt model download, inference, model training và evaluation.

Clustering pipeline gồm snapshot từ Neo4j, feature engineering, train/select model, sinh cluster labels và writeback. Feature có thể gồm Node2Vec, text/TF-IDF, alias/name và graph features tùy config. HDBSCAN xây dựng hierarchy dựa trên mật độ và trích xuất cụm ổn định từ hierarchy [4]; đây là cơ sở thuật toán, không phải bằng chứng rằng cấu hình hiện tại tối ưu. HDBSCAN là lựa chọn champion được ghi trong experiment artifacts; PCA/UMAP và các thuật toán khác phải được xem theo pipeline/config cụ thể, không suy luận chúng cùng chạy trong serving API. `AppStore` tải `best_labels.parquet`, `cluster_labels.json`, `technologies.parquet` từ MinIO hoặc local filesystem.

Kết quả runtime sau rebuild: tag `2026-07-25-0841`, 170 dòng labels; 131 technology thuộc 26 cụm, 39 noise. Snapshot technology parquet riêng có 407 dòng, nhưng health API thống kê các technology trong map labels, vì thế con số serving `n_techs_total=170` không phải tổng số technology trong file raw snapshot. Snapshot tag `2026-07-25-1009` thiếu object; Compose hiện ghim mặc định service sang `0841`.

Retrain khởi động tự động thất bại ở `pipelines.stage_03_train`: `ImportError: cannot import name 'FallbackAsyncAdaptedQueuePool' from sqlalchemy.pool`; container cài SQLAlchemy `2.1.9`. Stage 04 labeling, stage 05 writeback và publish MinIO chưa chạy trong lần đó. Đây là lỗi dependency tương thích cần xử lý trước khi tuyên bố pipeline retrain end-to-end hoạt động.

## 8. Backend, frontend và tích hợp

Spring WebFlux cung cấp các API về tài khoản, analytics, graph, chat, clustering, công ty, nghề nghiệp, notification, feed/messaging và admin. Frontend React gọi qua Nginx proxy; các trang sản phẩm hiện diện trong source. API catalog và user journey có tại [07-backend-frontend.md](07-backend-frontend.md).

Các GET runtime đạt HTTP 200 trong lần xác minh: Web (`5173/`), Spring (`8080/api/v1/health`), RAG (`8000/health`), Clustering (`8001/health`), Qdrant (`6333/`), Prometheus (`9090/-/healthy`), Grafana (`3001/api/health`) và Loki (`3100/ready`, sau khi khởi động). Đây là smoke checks cho availability, không kiểm chứng mọi endpoint/nghiệp vụ.

## 9. Build và runtime audit

Đã build thành công 8 image ứng dụng: web, backend, crawler, embedding-service, qdrant-writer, ai-rag-core, ml-clustering và data-platform. Compose pull image cho Kafka, PostgreSQL, Neo4j, Redis, MinIO, Qdrant, MailHog và stack observability. Build backend dùng `mvn clean package -DskipTests`; lượt này không chạy test suite.

Đã khởi chạy stack mặc định, profile `vector` và profile `observability`. Crawler vẫn dừng vì profile `crawl` không được bật; không phát sinh lượt crawl mới. Tại thời điểm kiểm tra, các API health chính và datastore healthchecks phản hồi. `data-platform`, embedding consumer, Qdrant writer, Kafka, Promtail và một số container không có HTTP healthcheck riêng; trạng thái process/consumer được kiểm tra qua Docker và logs.

Khởi động data-platform thực thi nhiều job do `RUN_JOBS_ON_START=true` trong môi trường Compose hiện tại:

- Neo4j article/job sync và PostgreSQL gold ETL hoàn thành.
- Neo4j enricher hoàn thành với số lượng update nêu tại mục 4.
- Embed trigger trả `started`; RAG xử lý và ghi log không có Article mới cần embed.
- Tech dedup nhận Groq HTTP 400 `json_validate_failed`.
- Clustering retrain lỗi ở stage 03 do SQLAlchemy/DVC import conflict.
- Consumer groups đang active gồm data-platform bronze/silver, embedding articles/jobs, Qdrant writer, Neo4j writer, notification dispatcher và `techradar-group`.

Vì startup jobs đã ghi dữ liệu theo thiết kế, trạng thái database sau rebuild không còn là snapshot chỉ đọc của audit trước. Chi tiết lần chạy đầu ở [13-rebuild-runtime-addendum.md](13-rebuild-runtime-addendum.md), kết quả sửa lỗi và retrain ở [14-runtime-fixes-addendum.md](14-runtime-fixes-addendum.md).

## 9.1. Cập nhật runtime sau khi sửa lỗi

Ngày 03-12-2026, hai lỗi trong lần chạy trước đã được xử lý và xác minh bằng runtime: SQLAlchemy được giới hạn ở nhánh 2.0 để tương thích MLflow 2.16.2; tech dedup gọi Groq theo lô nhỏ, có giới hạn tốc độ và retry 429. Job dedup hoàn tất, clustering retrain chạy đủ năm stage, publish snapshot `2026-12-03-1135` và cập nhật MinIO latest manifest. API hiện phục vụ tag đó với 167 công nghệ có nhãn, 117 technology trong 12 cụm và 50 noise. Chi tiết ở [14-runtime-fixes-addendum.md](14-runtime-fixes-addendum.md); các lỗi ban đầu trong mục 9 là lịch sử trước khi sửa.

### 9.2. Sự cố gán nhãn cụm sau retrain và khắc phục

Kiểm tra sâu UI/API sau khi chụp demo phát hiện snapshot `2026-12-03-1135` có membership của 12 cụm nhưng cả 12 nhãn là `UNLABELED`, vì Groq trả 404 cho model `llama-3.3-70b-versatile`. UI mặc định lọc `is_coherent=true`, do đó hiện rỗng. Cấu hình đã được sửa sang `openai/gpt-oss-120b`; 12 nhãn của snapshot hiện hành được tái tạo bằng labeling-only, ghi lên MinIO/cache và nạp lại vào service. Kết quả API trả 9 cụm LLM đánh giá mạch lạc, 3 Mixed/Noise, 0 `UNLABELED`; UI hiện 9 thẻ ở bộ lọc mặc định. Membership không đổi. Đây là nhãn tự động, không phải đánh giá chuyên gia. Root cause, lệnh phục hồi và giới hạn xem [16-clustering-label-failure-and-fix.md](16-clustering-label-failure-and-fix.md).

## 10. Bằng chứng thực nghiệm hiện có

### RAG

Các artifact MLflow cũ ghi bốn biến thể local, mỗi biến thể 13 query: baseline, selector, expansion và full. Metric local faithfulness là word-overlap proxy; relevancy là cosine embedding. Full đạt proxy faithfulness `0.5487`, relevancy `0.9087`, latency trung bình `15.725 s`, trên bộ nhỏ này. Các metric này không phải metric RAGAS; RAGAS đề xuất đánh giá riêng chất lượng retrieval/context, faithfulness và generation [3]. Chưa có đủ thông tin về repeated runs, confidence interval, domain-reviewed ground truth hoặc kiểm soát biến để kết luận tổng quát. Không chạy benchmark mới trong lượt rebuild.

### Clustering

Artifact baseline cũ dùng snapshot `2026-05-13`, title-only TF-IDF và `N=40` sau lọc noise. Báo cáo ghi KMeans Silhouette `0.1715`; HDBSCAN champion Silhouette `0.4035`, DBCV `0.2477`, noise `0.317`. Các model dùng feature/algorithm khác nhau, nên đây không phải ablation cô lập. Quan hệ `RELATED_TO` quá thưa trong baseline để làm ground truth đánh giá.

Chi tiết metric, nguồn artifact và threats to validity nằm trong [09-experimental-evaluation.md](09-experimental-evaluation.md). Không được diễn giải các số trên thành hiệu quả sản phẩm hoặc chứng cứ superiority của một phương pháp.

## 11. Đề xuất chương trình thực nghiệm

### Thí nghiệm A — So sánh retrieval

- **Câu hỏi:** graph/SQL retrieval cải thiện coverage evidence so với vector-only không?
- **Biến độc lập:** vector-only; vector+graph; vector+graph+SQL; đầy đủ expansion/reranker.
- **Kiểm soát:** corpus snapshot, query set, prompt, LLM, top-K ngân sách, máy và cache.
- **Đơn vị:** query, phân tầng technology lookup, relational, trend analytics, multi-hop.
- **Metrics:** Recall@K, MRR/nDCG, context precision/recall được chấm, answer faithfulness và groundedness bằng judge đã hiệu chuẩn, p50/p95 latency, token/cost.
- **Thiết kế:** paired queries, ít nhất ba lần chạy khi có nondeterminism; bootstrap CI và adjudication của người đánh giá.

### Thí nghiệm B — Graph depth và ngân sách context

So sánh depth `0/1/2` và giới hạn context cố định. Ghi số node/edge, token, độ chính xác evidence, answer quality và latency. Kiểm tra riêng câu hỏi cần multi-hop và câu đơn giản.

### Thí nghiệm C — Selector

Tạo nhãn retrieval branch cần thiết cho tập query được domain reviewer duyệt. Đo precision/recall từng branch, exact strategy accuracy, chi phí dư thừa và latency. So sánh rule hiện tại với baseline “all retrievers” và “vector only”; không tuyên bố ML selector trước khi có dữ liệu huấn luyện và held-out evaluation.

### Thí nghiệm D — Clustering

Đóng băng snapshot và feature matrix; chạy leave-one-feature-group-out, nhiều random seeds và cấu hình density. Báo Silhouette/DBCV cùng coverage, noise ratio, cluster size distribution, stability (ARI/NMI giữa runs) và đánh giá chuyên gia về coherence. Giữ tập technology mới làm external validation.

## 12. Đe dọa tính hợp lệ và giới hạn

- **Construct validity:** local word overlap/cosine không tương đương metric RAGAS hay đánh giá chuyên gia.
- **Internal validity:** ablation cũ dùng cấu hình/feature khác nhau; nhiễu do cache, LLM stochasticity và thời gian phản hồi chưa được kiểm soát.
- **External validity:** query set nhỏ, snapshot cũ và corpus riêng không đại diện toàn thị trường IT Việt Nam.
- **Data validity:** alias, extraction và crawling có thể gây thiếu, trùng, lệch nguồn hoặc lệch thời gian.
- **Operational validity:** healthy endpoint chứng minh process/health condition, không chứng minh chất lượng nghiệp vụ hoặc khả năng chịu tải.
- **Reproducibility:** cần version hóa code commit, model revision, prompt, corpus snapshot, environment, seeds và artifacts.
- **Dependency reliability:** clustering retrain bị chặn bởi dependency import conflict trong image hiện tại.
- **LLM dependence:** tech dedup thất bại với JSON validation từ provider; retry/fallback và schema validation cần đánh giá.

## 13. Kết luận

TechRadar VN đã có implementation đáng kể cho ứng dụng phân tích, data platform, Knowledge Graph, Graph RAG và clustering. Lượt build chứng minh các image được đóng gói; runtime GET chứng minh các dịch vụ chính có thể phản hồi. Hai mức bằng chứng này không chứng minh end-to-end quality.

Những điểm đã xác minh rõ nhất trong lượt hiện tại gồm RAG health/Neo4j connectivity; khắc phục dependency DVC/SQLAlchemy và hoàn tất retrain clustering; tech dedup xử lý 272 tên chưa có alias qua Groq theo lô; và phục vụ snapshot `2026-12-03-1135` từ MinIO. Các việc có giá trị nghiên cứu cao tiếp theo là xây tập query và ground truth đã duyệt; thực hiện paired RAG ablation; đo graph coverage và latency; lưu đầy đủ provenance cho mỗi run.

## 14. Dàn ý thuyết trình 15–18 phút

| Thời lượng | Nội dung |
|---|---|
| 1 phút | Bài toán và đối tượng sử dụng |
| 2 phút | Kiến trúc tổng thể, service boundaries |
| 2 phút | Data flow Bronze → Silver → Gold và các database |
| 2 phút | Knowledge Graph schema, entity resolution và enrichment |
| 4 phút | Hybrid Graph RAG: rule selector, Neo4j vector/graph, SQL, reranker, LLM |
| 2 phút | Clustering pipeline và artifact lifecycle |
| 2 phút | Kết quả thực nghiệm có sẵn và giới hạn metric |
| 2 phút | Runtime audit, lỗi đã xác nhận và kế hoạch thực nghiệm |

Thông điệp học thuật nên nhấn mạnh ranh giới giữa “đã có implementation”, “đã chạy được”, “đã đo bằng benchmark” và “đã chứng minh có hiệu quả”.

## Tài liệu tham khảo

1. P. Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,” *Advances in Neural Information Processing Systems*, vol. 33, 2020. [Proceedings paper](https://papers.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html).
2. D. Edge et al., “From Local to Global: A Graph RAG Approach to Query-Focused Summarization,” arXiv:2404.16130, 2024. [arXiv:2404.16130](https://arxiv.org/abs/2404.16130).
3. S. Es, J. James, L. Espinosa-Anke, and S. Schockaert, “RAGAS: Automated Evaluation of Retrieval Augmented Generation,” arXiv:2309.15217, 2023. [arXiv:2309.15217](https://arxiv.org/abs/2309.15217).
4. R. J. G. B. Campello, D. Moulavi, and J. Sander, “Density-Based Clustering Based on Hierarchical Density Estimates,” in *Advances in Knowledge Discovery and Data Mining*, LNCS 7819, 2013, pp. 160–172. [doi:10.1007/978-3-642-37456-2_14](https://doi.org/10.1007/978-3-642-37456-2_14).
