# 12 — Phụ lục kiểm tra Docker runtime

> **Phạm vi lịch sử:** tài liệu này ghi nhận trạng thái tại lần kiểm tra trước khi build/khởi động lại. Runtime mới nhất và các tác vụ startup được ghi trong [13-rebuild-runtime-addendum.md](13-rebuild-runtime-addendum.md); không dùng trạng thái container cũ bên dưới làm mô tả hiện thời.

## Phạm vi

Kiểm tra Docker bắt đầu bằng các lệnh chỉ đọc vào **2026-12-03**. Sau khi người dùng cung cấp Groq key mới và cho phép thao tác, `.env` ignored được cập nhật mà không hiển thị key; chỉ nhóm `ai-rag-core` cùng dependency bắt buộc Postgres, Neo4j, Redis được khởi động/recreate để kiểm tra. Không khởi động Spring, crawler, Data Platform, ML Clustering hay Kafka ingestion; không chạy migration, build hoặc test. Không truy vấn DB trực tiếp. Các timestamp trong log là UTC trừ khi nguồn ghi khác.

## Trạng thái hiện tại tại thời điểm kiểm tra

- Docker context: `desktop-linux`.
- Lúc bắt đầu kiểm tra, không có container nào đang chạy và không có port listener TechRadar.
- Sau lần kiểm tra giới hạn, `techradar-rag`, `techradar-postgres`, `techradar-neo4j`, `techradar-redis` đang chạy và healthcheck healthy; port 8000/5432/7474/7687/6379 được mở theo Compose.
- Spring, Clustering, crawler, Data Platform, Kafka, MinIO và Qdrant vẫn dừng.
- App containers trước đó thoát khoảng **2026-11-29 03:41 UTC**.
- Container state ghi `OOMKilled=false` cho các container đã kiểm tra. Exit code 137 riêng lẻ không đủ để kết luận OOM; log có graceful shutdown cho Spring/Uvicorn và shutdown request cho Neo4j/PostgreSQL.

| Container | State gần nhất | Exit | Health cuối lưu | Ghi chú |
|---|---|---:|---|---|
| `techradar-spring-api` | stopped | 137 | unhealthy sau khi stop | Probe cuối bị connection refused vì process đã dừng |
| `techradar-rag` | running | 0 (recreated) | healthy | Smoke request LLM trả HTTP 200 |
| `techradar-clustering` | stopped | 137 | unhealthy trong lần chạy cũ | `/health` trả 503 trước khi stack dừng |
| `techradar-neo4j` | running | — | healthy | `GET /health` của RAG xác nhận kết nối |
| `techradar-postgres` | running | — | healthy | Compose healthcheck pass |
| `techradar-redis` | running | — | healthy | Compose healthcheck pass |
| `techradar-minio` | stopped | 0 | unhealthy sau khi stop | Chưa kiểm tra object store live |

Health “unhealthy” trong metadata cuối cùng không đồng nghĩa service hỏng khi đang chạy: các probe cuối của nhiều container xảy ra sau khi stop và báo connection refused. Clustering khác ở chỗ nó trả HTTP 503 lặp lại khi server còn chạy.

## Xác minh Groq sau khi cập nhật cấu hình

Log ngày **2026-11-29** từng có Groq 401 `expired_api_key`. Người dùng sau đó cung cấp key mới. Giá trị được ghi vào `.env` local vốn bị Git ignore; không in ra terminal/report. Compose xác nhận `LLM_PROVIDER=groq` và key được cấu hình.

Request đầu tiên sau khi nạp key trả model error 404 cho `llama-3.3-70b-versatile`, nên đó là cấu hình model cũ chứ không còn lỗi `expired_api_key`. Groq thông báo model này ngừng hoạt động từ **2026-08-16** và đề xuất `openai/gpt-oss-120b` làm model thay thế. [Tài liệu deprecation của Groq](https://console.groq.com/docs/deprecations).

`LLM_MODEL` được đổi trong `.env` sang `openai/gpt-oss-120b`; sau đó container RAG được recreate để nạp biến mới. Xác minh tiếp theo:

- `LLM_PROVIDER=groq`, model đúng ID thay thế, `GROQ_API_KEY` có giá trị (không in giá trị).
- RAG/PostgreSQL/Neo4j/Redis health đều healthy.
- `GET /health` trả `status=ok`, `neo4j=true`.
- Một `POST /internal/ai/llm-summary` trả HTTP 200 và summary dài 492 ký tự.

Đây xác nhận key/model/provider call hoạt động cho một request, không chứng minh chất lượng câu trả lời, độ ổn định dài hạn, hạn mức/quota hay các endpoint khác.

## Phát hiện 1 — ML Clustering không có artifacts để phục vụ API

`techradar-clustering` log ngày 2026-11-29 ghi:

- Requested tag `2026-07-25-1009`.
- Không tải được `models/2026-07-25-1009/best_labels.parquet` từ MinIO với bucket/prefix đã cấu hình.
- Store khởi động ở trạng thái rỗng: `n_techs=0`, `n_clusters=0`.
- Health endpoint lặp HTTP 503.

Source `services/ml-clustering/app/store.py` bắt lỗi download/load và gọi `_init_empty()`. `app/main.py` trả 503 khi `store.data_available=False`. Vì thế triệu chứng và nguyên nhân gần trực tiếp đã rõ: artifact snapshot không load được. Log không cho biết đủ để phân biệt object không tồn tại, sai bucket/prefix, lỗi quyền hay lỗi kết nối MinIO.

`published/2026-05-13` trong workspace không chứng minh rằng artifact cho tag `2026-07-25-1009` đã được publish vào MinIO. Cần khi stack chạy lại kiểm tra manifest/bucket/key chỉ đọc, rồi mới xác định cụ thể sự lệch snapshot/tag.

## Phát hiện 2 — LLM provider credential lỗi trong run tháng 11

`techradar-rag` log ngày **2026-11-29** chứa các lỗi Groq HTTP 401 với mã `expired_api_key`, ảnh hưởng ít nhất tới report, forecast/recommendation và interview workflows. Log không chứa key plaintext trong đoạn được dùng để lập báo cáo; giá trị credential không được đọc.

Điều này xác nhận provider call thất bại trong lần chạy đó. Nó không cho biết credential nào được cấu hình hiện nay, không phải bằng chứng mọi RAG request đều thất bại, và không nên thử key bằng cách in env/log. Khi service hoạt động lại, cần xác thực provider qua secret store và một request được kiểm soát.

## Phát hiện 3 — AI request metrics bị database constraint từ chối

Có ba nguồn bằng chứng khớp nhau:

1. PostgreSQL log ngày 2026-11-29 nhiều lần ghi `new row for relation "activity_log" violates check constraint "chk_activity_type"`.
2. Migration `apps/backend/src/main/resources/db/migration/V4__integrity_and_indexes.sql` chỉ chấp nhận `type IN ('visit', 'search')`.
3. `PostgresActivityLogRepository.recordAiRequest()` insert `type='ai_request'`. `AiProxyRequestHandler.recordAiRequest()` gọi asynchronous và `onErrorResume(e -> Mono.empty())`, nên lỗi ghi thống kê bị bỏ qua để không chặn phản hồi API. `LiveMetricsService` lại đếm `ai_request`.

Kết luận: logging AI request bị từ chối bởi schema constraint trong runtime tương ứng; chức năng dashboard/counters có thể thiếu hoặc luôn thấp. Vì write error bị swallow, user-facing AI request có thể vẫn tiếp tục, nhưng database phát sinh lỗi lặp lại. Đây là bug được xác nhận bằng source và log.

## Phát hiện 4 — Neo4j/Data Platform

Neo4j log ngày 2026-11-29 cho thấy Bolt `7687` và HTTP `7474` đã enabled trước shutdown; không có kết nối live hôm nay. Data Platform logs ngày **2026-10-06** ghi `neo4j_article_sync` thất bại do connection refused. Đây có thể là thứ tự khởi động/dependency timing ở lần chạy đó; vì timestamp khác lần chạy tháng 11 nên không gán nó là nguyên nhân của shutdown tháng 11.

## Hướng xử lý có thể kiểm chứng

Các bước sau cần thực hiện khi stack được chạy lại; chưa được thực hiện ở audit này:

1. Xác định vì sao app Clustering chọn tag `2026-07-25-1009`, rồi kiểm tra read-only object tồn tại ở MinIO đúng bucket/prefix/key. Chỉ sau đó mới quyết định republish hoặc đổi tag.
2. Sửa đồng bộ constraint và loại event `ai_request` (migration mới hoặc thiết kế schema phù hợp), sau đó thêm test cho migration/repository và xác nhận dashboard counter.
3. Cập nhật credential Groq an toàn qua secret configuration, không commit/in ra log, rồi kiểm tra health/provider call.
4. Khởi động có kiểm soát và xem xét thứ tự dependency Neo4j/MinIO/Kafka. Việc start stack có thể chạy Flyway và scheduler theo startup, nên phụ lục này không tự khởi động dịch vụ.

## Mức độ chắc chắn

| Nhận định | Mức độ |
|---|---|
| Không có TechRadar container/port live vào 2026-12-03 | Cao |
| Clustering health 503 do empty store sau artifact load failure | Cao |
| MinIO failure là object thiếu thay vì quyền/network/key sai | Chưa đủ bằng chứng |
| Groq key cũ hết hạn trong log ngày 2026-11-29 | Cao cho lần chạy đó |
| Groq key mới + `openai/gpt-oss-120b` thực hiện được một request end-to-end ngày 2026-12-03 | Cao cho request đơn; chưa phải reliability/quality evaluation |
| AI request event bị constraint từ chối | Cao |
| Exit 137 là OOM | Không được chứng minh; metadata ghi `OOMKilled=false` |
