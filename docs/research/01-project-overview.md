# 01 — Tổng quan dự án

## Phạm vi và mục tiêu

TechRadar VN là ứng dụng phân tích xu hướng công nghệ và thị trường việc làm IT tại Việt Nam, đồng thời có các chức năng cộng đồng và quản trị. Source hiện có frontend React, backend Java Spring WebFlux, các dịch vụ Python cho RAG và phân cụm, crawler, nền tảng dữ liệu Kafka/MinIO/PostgreSQL/Neo4j và hạ tầng Docker Compose. Tên dự án trong README là “TECHRADAR VN – Vietnamese Technology Trend and IT Job Market Analytics Powered by Hybrid Graph RAG”; đây là mô tả mục tiêu, không phải bằng chứng rằng mọi dịch vụ luôn chạy.

## Các nhóm chức năng

- Radar xu hướng, lịch sử và dự báo công nghệ; lương và so sánh công nghệ.
- Khám phá đồ thị tri thức, công ty, tin tuyển dụng, nghề nghiệp và cụm công nghệ.
- AI chat có truy xuất dữ liệu, tóm tắt, gợi ý nghề nghiệp, phỏng vấn và insight công ty.
- Tài khoản, hồ sơ, feed cộng đồng, nhắn tin, thông báo và các chức năng quản trị.
- Thu thập bài viết/tin tuyển dụng; xử lý, phân tích, đồng bộ và giám sát dữ liệu.

Các chức năng trên được biểu diễn bằng controller/service và giao diện trong source. Chưa xác minh chúng hoạt động end-to-end trong môi trường hiện tại.

## Cấu trúc cấp cao

```text
apps/
  backend/       Spring Boot/WebFlux API, domain modules, migrations
  web/           React + TypeScript SPA, Nginx
services/
  ai-rag-core/   FastAPI: retrieval, generation, chat, AI workflows
  ml-clustering/ pipeline phân cụm, API phục vụ nhãn/cụm
  crawler/       crawler bài viết và việc làm, Kafka producer
  embedding-service/ Kafka consumer tạo E5 embeddings
  qdrant-writer/ Kafka consumer ghi vector sang Qdrant
data-platform/   Bronze/Silver/Gold, scheduler, đồng bộ và audit
infrastructure/  cấu hình vận hành và monitoring
docs/            tài liệu kỹ thuật hiện có và nghiên cứu
```

## Stack đã thấy trong source/config

| Công nghệ | Vị trí sử dụng | Bằng chứng / trạng thái |
|---|---|---|
| React, TypeScript, Vite | `apps/web` | SPA và các trang/API clients có trong source; runtime chưa xác minh |
| Java, Spring Boot, WebFlux | `apps/backend` | Maven project, controller và cấu hình WebFlux |
| Python, FastAPI | `services/ai-rag-core`, `services/ml-clustering` | API và pipeline có implementation |
| PostgreSQL | Backend và data platform | migrations, repository/client và ETL |
| Neo4j | Graph, graph analytics, vector index | Cypher queries, client và sync jobs |
| Kafka | ingestion, extraction, embedding | producer/consumer code; profile Compose ảnh hưởng dịch vụ |
| MinIO | Bronze object storage | writer lưu JSON gzip |
| Redis | auth/cache/rate limit và trigger | adapters/listeners có trong code |
| Qdrant | `qdrant-writer` profile | cấu hình riêng; không phải vector backend của chat pipeline được khảo sát |
| E5 / BGE reranker / Vietnamese NER | AI services | model IDs và inference code; chất lượng chưa được xác nhận độc lập |

Chi tiết và căn cứ được lập tại [02-system-architecture.md](02-system-architecture.md), [06-ai-ml-analysis.md](06-ai-ml-analysis.md) và [11-technical-evidence-index.md](11-technical-evidence-index.md).

## Giới hạn kết luận

Đây là reverse engineering dựa trên source và một số artifact thực nghiệm đã tồn tại. Compose không chứng minh container đang chạy; model/config không chứng minh model đã được huấn luyện riêng hoặc pipeline đã được kiểm chứng end-to-end. `.env` không được đọc. Các thay đổi có sẵn trong working tree được giữ nguyên.
