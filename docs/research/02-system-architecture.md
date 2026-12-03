# 02 — Kiến trúc hệ thống

## Tổng quan

Frontend gọi API tương đối dưới `/api/v1`; Nginx phục vụ SPA và proxy `/api/` tới Spring API. Backend điều phối nghiệp vụ, lưu dữ liệu ứng dụng ở PostgreSQL/Neo4j/Redis, và gọi FastAPI cho một số chức năng AI. Pipeline ingestion dùng crawler → Kafka → Bronze/Silver, rồi đồng bộ PostgreSQL Silver sang Neo4j Gold và bảng analytics. Compose hiện tại là bằng chứng cấu hình ở working tree; không phải trạng thái runtime.

```mermaid
flowchart LR
  U[Người dùng] --> W[React SPA]
  W --> N[Nginx]
  N -->|/api/v1| J[Spring Boot WebFlux]
  J --> PG[(PostgreSQL)]
  J --> G[(Neo4j)]
  J --> R[(Redis)]
  J --> A[FastAPI ai-rag-core]
  J --> C[FastAPI ml-clustering]
  CR[Crawlers] --> K[Kafka]
  K --> B[Bronze writer]
  B --> M[(MinIO raw)]
  B --> PG
  K --> X[Spring Kafka extraction]
  X --> K
  K --> S[Silver processor]
  S --> PG
  PG -->|scheduled sync/enrichment| G
  G -->|analytics ETL| PG
  K --> E[Embedding service]
  E --> K
  K --> QW[Qdrant writer]
  QW --> Q[(Qdrant, vector profile)]
```

## Trách nhiệm dịch vụ

| Thành phần | Vai trò theo source/config |
|---|---|
| `apps/web` | React SPA, API clients và giao diện analytics, graph, chat, clusters, social, admin |
| `apps/backend` | Spring WebFlux gateway và nghiệp vụ; controller theo feature/domain |
| `services/ai-rag-core` | FastAPI cho chat/RAG, generation và AI endpoints; dùng Neo4j, PostgreSQL và Redis theo config |
| `services/ml-clustering` | Trích xuất snapshot, feature engineering, train/evaluate, label/writeback; API cho tra cứu và điều khiển pipeline |
| `services/crawler` | Nhiều crawler và Kafka producer; có một số fallback lưu file/CSV |
| `data-platform` | Bronze/Silver consumer, scheduled Gold sync/enrichment, analytics ETL và audit |
| `embedding-service`, `qdrant-writer` | Nhánh Kafka riêng để tạo embedding và ghi Qdrant |

## Luồng chat

`ChatController` nhận request; service lưu/đọc lịch sử và gọi Python qua client; Nginx chuyển tiếp browser request vào Spring. FastAPI `/chat` và `/chat/stream` gọi chat service rồi RAG pipeline. Streaming dùng SSE; Nginx tắt buffering cho đường stream. Cấu hình internal token có thể bật xác thực giữa gateway và Python; cấu hình rỗng trong app settings sẽ bỏ kiểm tra, nên phải xem deployment env trước khi kết luận mức bảo vệ thực tế.

## Lưu trữ và ranh giới

- PostgreSQL: dữ liệu ứng dụng, lịch sử chat, Silver catalog, pipeline run và bảng analytics.
- Neo4j: node/relationship miền công nghệ, bài viết, việc làm, công ty; chat vector retriever gọi Neo4j vector index.
- MinIO: đối tượng raw Bronze gzip JSON.
- Redis: các chức năng cache/security/rate limit và pub/sub trigger được cấu hình trong các module.
- Qdrant: có writer theo profile `vector`; không thấy chat `vector_search` truy vấn Qdrant.

## Deployment và giới hạn

`docker-compose.yml` định nghĩa web, Spring API, Python services và datastore. Ghi chú Compose cho biết `qdrant-writer`/vector stack cần profile `vector`. File này đang có chỉnh sửa từ trước trong working tree; sơ đồ phản ánh nội dung hiện tại, không khẳng định config đó đã deploy. Chưa kiểm tra kết nối, health status hay end-to-end.

## Căn cứ chính

`apps/web/nginx.conf`, `apps/web/src/utils/apiClient.ts`, `apps/backend/src/main/java/...`, `docker-compose.yml`, `services/ai-rag-core/app/main.py`, `services/ai-rag-core/app/core/pipeline.py`, `data-platform/{bronze,silver,gold,scheduler}`.
