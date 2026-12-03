# 07 — Backend và Frontend

## Backend

`apps/backend` là Spring Boot WebFlux Maven application, tổ chức theo feature/domain với controller, application/domain và adapter/repository. Các nhóm nổi bật gồm auth/user, radar/trend, company, graph, chat/AI proxy, career, forecast, clustering, social/feed, messaging, notification và admin. PostgreSQL schema thay đổi qua Flyway migrations; Neo4j, Redis, Kafka và Python services được tích hợp theo module/config.

## API catalog rút gọn

Base path `/api/v1` do frontend API client dùng; controllers khai báo feature path.

| Method | Endpoint (feature path) | Mục đích |
|---|---|---|
| GET/POST | `/chat`, `/chat/session`, `/chat/sessions`, `/chat/session/{id}/messages` | Chat session và lịch sử |
| POST | `/chat/session/{id}/messages/stream` | Chat stream SSE |
| GET | `/graph/explore`, `/graph/road_analysis`; POST `/graph/filter` | Khám phá/lọc graph |
| GET | `/companies`, `/companies/{id}/similar`, `/companies/{id}/health-score`, `/companies/{id}/mentions` | Tra cứu công ty |
| GET | `/clustering/clusters`, `/clustering/clusters/{id}`, `/clustering/tech/{name}/cluster` | Đọc kết quả cụm |
| POST | `/clustering/predict/batch` | Dự đoán theo batch |
| POST | `/compare/llm-summary`, `/chat/summarize`, `/recommend`, `/interview` | AI proxy/workflows |
| POST | `/admin/clustering/pipeline/trigger` | Trigger pipeline quản trị |
| GET/POST | `/admin/kg-review/...` | Review alias/duplicate graph |

Đây là danh mục chọn lọc từ controller annotations, không phải kiểm thử API.

## Frontend

`apps/web` là React/TypeScript SPA. `App.tsx`/layouts định nghĩa trải nghiệm người dùng và admin; `src/api/*Service.ts` gọi backend qua `utils/apiClient.ts`; các trang gồm trend dashboard, salary, compare, companies, graph explorer, cluster dashboard, career, chat, report, interview, feed/profile và admin pages. Nginx fallback về `index.html` cho client-side routing và proxy `/api/` sang Spring.

Các client API và page implementation là bằng chứng giao diện/tích hợp trong source, không chứng minh mọi thao tác thành công khi backend/data service chạy.

## Journey ví dụ: chat

1. User nhập query ở chat page.
2. Frontend chat service gọi API, hoặc stream SSE.
3. Nginx proxy request đến Spring `ChatController`.
4. Spring chat service gọi Python RAG endpoint và quản lý session/history.
5. Python trích entities, chọn retrievers, rerank và gọi LLM.
6. Response gồm answer, sources/metadata; streaming chuyển token và event hoàn tất.

## Kiểm soát truy cập và lỗi

Có shared security utilities, auth/rate limiting, global exception handlers và internal Python auth dependencies. Mức bảo vệ hiệu lực phụ thuộc deployment configuration; không đọc secrets hay kiểm tra runtime trong nghiên cứu này.
