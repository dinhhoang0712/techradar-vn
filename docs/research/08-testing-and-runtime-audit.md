# 08 — Kiểm thử và runtime audit

## Kết quả kiểm tra Docker ngày 2026-12-03

Đã kiểm tra Docker context `desktop-linux`, container list, trạng thái health đã lưu, port listener và log của các container TechRadar. Lúc bắt đầu kiểm tra, **không có container nào chạy**. Container app gần nhất trước đó thoát ngày **2026-11-29 khoảng 03:41 UTC**.

Những điều dưới đây là bằng chứng từ lần chạy trước, không phải trạng thái live hiện tại:

- `techradar-rag`, `techradar-clustering`, `techradar-spring-api`, Neo4j và các datastore đều ở trạng thái exited. Một số exit code là 137, nhưng Docker ghi `OOMKilled=false`; log có shutdown signal/clean shutdown ở một số service. Vì vậy không kết luận OOM từ exit code 137.
- ML Clustering log ngày **2026-11-29** ghi không tải được `best_labels.parquet` từ MinIO cho tag `2026-07-25-1009`, rồi `Store ready` với 0 technology/0 cluster. `/health` lặp lại HTTP 503. Đây là nguyên nhân trực tiếp đã xác nhận cho health failure; việc object thiếu hay truy cập MinIO lỗi cần kiểm tra khi datastore hoạt động.
- Log RAG ngày **2026-11-29** có Groq 401 `expired_api_key` ở các LLM workflows. Không ghi hoặc đọc giá trị key. Đây là lỗi tích hợp provider trong lần chạy đó, không xác định tình trạng key hiện tại.
- PostgreSQL log ngày **2026-11-29** có nhiều lần `activity_log` vi phạm `chk_activity_type`. Source hiện tại cho thấy migration chỉ chấp nhận `visit`/`search`, trong khi adapter ghi `ai_request`; AiProxy handler nuốt lỗi ghi thống kê. Điều này giải thích lỗi log và có thể làm số AI requests trên dashboard không tăng.
- Data Platform có log lịch sử ngày **2026-10-06** về Neo4j connection refused khi chạy Article Sync. Do thời điểm khác lần chạy tháng 11, không coi đây là lỗi hiện tại.

Sau khi người dùng cung cấp Groq key mới, đã cập nhật `.env` local (ignored by Git), đặt `LLM_MODEL=openai/gpt-oss-120b`, rồi recreate riêng `ai-rag-core`. Chỉ RAG cùng PostgreSQL, Neo4j và Redis được khởi động. Health của các service này chuyển healthy; `GET /health` trả `status=ok`, `neo4j=true`. Một request qua `/internal/ai/llm-summary` hoàn tất `HTTP 200` với phần tóm tắt không rỗng. Đây là xác nhận runtime đơn lẻ, không phải đánh giá chất lượng model.

Spring API, crawler, Data Platform, Clustering, embedding/Qdrant writer và các service khác vẫn chưa được khởi động. Không chạy test, build, migration, crawler hay pipeline; không đọc/hiển thị nội dung `.env`. Chi tiết được ghi trong [12-runtime-findings.md](12-runtime-findings.md).

## Bằng chứng kiểm thử có trong repository

Source có:

- Unit tests backend trong `apps/backend/src/test/java`.
- Integration tests backend như chat, graph, clustering, auth và user profile.
- Unit/API tests Python trong `services/ai-rag-core/tests`, `services/ml-clustering/tests` và `data-platform/tests`.
- Frontend unit/component tests dùng Vitest trong `apps/web/src`.

Sự tồn tại của test không đồng nghĩa test đã chạy hoặc pass. Không ghi số pass/fail trong báo cáo này.

## Cấu hình triển khai

`docker-compose.yml` định nghĩa dịch vụ, dependency, healthcheck và profile. Qdrant stack nằm dưới profile `vector` theo comment cấu hình hiện hành. Compose đang modified từ trước; báo cáo phản ánh working-tree snapshot. Runtime hiện chỉ có RAG cùng PostgreSQL, Neo4j và Redis; phần còn lại vẫn chưa kiểm chứng.

## Rủi ro/điểm cần xác minh ở lần chạy sau

- Kết nối và schema thực của PostgreSQL, Neo4j, Kafka, Redis, MinIO, Qdrant.
- Môi trường secrets, token nội bộ và provider keys mà không đưa giá trị nhạy cảm vào báo cáo.
- Kafka commit/retry và race giữa raw/extracted trong Silver.
- Tương thích schema graph/vector index với truy vấn đang dùng.
- Python/Java build dependency consistency và migration behavior.
- Sau khi stack được khởi động theo chỉ dẫn, xác nhận artifact MinIO đúng tag/prefix và health `/health`.
- Kiểm tra provider LLM dùng credential còn hiệu lực bằng một request được kiểm soát.
- Chạy test suites trong môi trường cô lập có kiểm soát, sau khi được yêu cầu.

## Nhãn trạng thái dùng trong bộ tài liệu

`IMPLEMENTED` = có logic source; `CONFIGURED` = có cấu hình; `INTEGRATED` = có đường gọi; `TESTED` = có kết quả test cụ thể; `RUNNING` = quan sát runtime; `PARTIAL` = mới một phần; `UNKNOWN` = thiếu bằng chứng. Không gán `RUNNING` cho trạng thái hiện tại; log chứng minh một số service từng khởi động và nhận request ngày 2026-11-29.
