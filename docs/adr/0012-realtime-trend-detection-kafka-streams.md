# ADR-0012: Realtime trend detection bằng Kafka Streams (`trend-detector`)

**Status**: Accepted

## Context

[ADR-0005](./0005-transactional-outbox-trend-alerts.md) đã có `trend.alerts`, nhưng đó là phát
hiện xu hướng theo **tháng** (MoM growth), tính 1 lần/ngày lúc 3:00 AM qua
`RadarAnalyticsEtlService.rebuild()` dựa trên bảng Postgres `tech_analytics`. Cơ chế đó không phát
hiện được đột biến xảy ra trong vài giờ — ví dụ 1 công nghệ đột nhiên xuất hiện dồn dập trong
bài viết/tin tuyển dụng cùng thời điểm 1 sự kiện ra mắt — vì phải đợi tới lần rebuild theo lịch
tiếp theo, và tín hiệu "tăng đột biến trong ngày" bị San phẳng khi gộp theo tháng.

`extracted_articles`/`extracted_jobs` (do `KafkaExtractorService` bên `apps/backend` ghi lên) đã
là topic multi-consumer — `embedding-service` (xem `docker-compose.yml`, comment
"Pipeline: Spring Boot KafkaExtractorService -> extracted_articles/extracted_jobs ->
embedding-service -> ...") đọc cùng 2 topic này để sinh vector, độc lập với `apps/backend`. Thêm
1 consumer thứ 3 (windowed count + anomaly score) đi theo đúng pattern đó không phải vấn đề — vấn
đề là *chạy ở đâu*.

Kafka Streams có mô hình threading riêng: mỗi stream thread poll+process trực tiếp, có thể
block khi flush state store/changelog — về căn bản xung đột với giả định "toàn bộ request path
non-blocking" mà [ADR-0002](./0002-webflux-reactive-stack.md) đặt ra cho `apps/backend`. Nhúng
`KafkaStreams` (hay bất kỳ Kafka Streams topology nào) vào cùng process WebFlux có nguy cơ 1
stream thread block event loop reactor, hoặc ngược lại GC pressure từ phía WebFlux ảnh hưởng độ
trễ rebalance của Kafka Streams — 2 mô hình threading không nên chia sẻ 1 JVM/process.

## Decision

Tách hẳn thành 1 service Java 21/Maven độc lập, `services/trend-detector`, dùng Kafka Streams DSL
thay vì plain consumer (cần windowed state, không phải chỉ đọc-rồi-forward như
`embedding-service`):

1. **Topology** (`TrendDetectionTopology`, pure `(AppConfig) -> Topology`, không I/O — test được
   bằng `TopologyTestDriver`): 2 nhánh song song đọc `extracted_articles`/`extracted_jobs`,
   `flatMap` mỗi record thành nhiều cặp `(tên công nghệ, 1)` (đổi key → Kafka Streams tự tạo
   internal repartition topic), `groupByKey` + `TimeWindows` tumbling (mặc định 6h, grace 15 phút)
   + `count()` (materialized, changelog-backed) + `suppress(untilWindowCloses)` — bắt buộc, vì
   thiếu bước này `count()` sẽ emit lại mỗi khi có record mới thay vì đợi window đóng hẳn.
2. **`SpikeDetectionProcessor`**: nhận count của mỗi window đã đóng, giữ baseline EWMA
   (mean + variance) theo từng `(technology, sourceType)` trong 1 state store persistent
   (`ewma-baseline-store`, changelog-backed để tự phục hồi sau restart, không cần snapshot ngoài).
   z-score bắt buộc tính so với **stddev TRƯỚC khi cập nhật baseline**, không phải sau — nếu tính
   theo stddev sau, chính spike đó sẽ tự làm phình variance đủ để che chính nó (xem docstring
   `EwmaMath.update`: z-score theo cách tính sai bị chặn trần quanh 2.18 ở alpha=0.3, không bao
   giờ vượt nổi ngưỡng 3.0 mặc định — spike thật cũng không bao giờ bắn được alert).
3. Alert (`trend.spikes`) chỉ bắn khi đủ **4 điều kiện đồng thời**: đã có baseline (không phải
   window đầu tiên của key đó), đã thấy đủ `baselineMinWindows` (mặc định 3) cửa sổ trước đó,
   `zScore >= spikeZScoreThreshold` (mặc định 3.0 — "3-sigma"), `count >= spikeMinCount` (mặc định
   5, sàn tuyệt đối để 1→2 mention không bị tính là "spike" lúc dữ liệu còn thưa), và window không
   cũ hơn `alertMaxStalenessMs` (mặc định 24h) so với stream time — điều kiện cuối để lần chạy đầu
   (replay lại toàn bộ topic từ offset 0) vẫn dùng dữ liệu cũ để "làm nóng" baseline miễn phí,
   nhưng không bắn hàng loạt alert trễ cho các window đã đóng từ lâu.
4. `PROCESSING_GUARANTEE_CONFIG = EXACTLY_ONCE_V2` (`Main.java`) — không phải yêu cầu nghiệp vụ
   bắt buộc (mất/lặp 1 alert spike không gây hậu quả nghiêm trọng như mất dữ liệu tài chính), mà
   là lựa chọn có chủ đích để trực tiếp thực hành cơ chế exactly-once của Kafka Streams trên chính
   pipeline stream/state-store này — chấp nhận đánh đổi hiệu năng/vận hành (transaction
   coordinator, thêm round-trip commit) để có bài tập thực tế, xem "Consequences" bên dưới.
   `REPLICATION_FACTOR_CONFIG = 1` cho các internal changelog/repartition topic tự sinh, khớp
   cluster Kafka single-broker hiện tại (`docker-compose.yml`, service `kafka`).
5. Deploy như 1 service riêng: `Dockerfile` build multi-stage (Maven → JRE Alpine), health check
   HTTP riêng (`HealthServer`, port 8090) — không dùng chung actuator với `apps/backend`. Khai báo
   trong `docker-compose.yml` sau profile riêng `trends` (không gộp vào `vector` — không liên
   quan Qdrant/embedding), với `healthcheck` gọi `/health` và volume riêng cho RocksDB state dir.
6. Tiêu thụ ở `apps/backend`: `TrendSpikeAlertDispatcher` (`@KafkaListener` trên `trend.spikes`,
   luôn bật — không có cờ `enabled` vì không tốn chi phí khi im lặng) fan-out cho cùng tập
   subscriber của `trend.alerts` (`NotificationRepository.findTrendSubscribers`, theo công nghệ
   trong `user_profile`) — một spike vẫn là về đúng công nghệ đó nên không cần khái niệm subscribe
   riêng. Khác với `TrendAlertDispatcher`, dispatcher này **không** gọi `/summarize` của
   ai-rag-core để làm giàu nội dung: spike có thể lặp lại mỗi window (vài giờ/lần), gọi LLM mỗi
   lần sẽ nhân chi phí theo số window một công nghệ còn "nóng" — số liệu thô đã đủ cho 1 ping
   real-time. Topic `trend.spikes` đăng ký trong `KafkaConfig.TOPIC_SPECS` như mọi topic khác
   (1 partition, giống `trend.alerts`), theo đúng pattern các topic khác mà `apps/backend` không
   tự sản xuất nhưng vẫn là nơi khai báo tập trung (`article_vectors`/`job_vectors` cũng vậy).

Không tái sử dụng transactional outbox pattern của ADR-0005: `trend-detector` không có bước ghi
Postgres nào cần đồng bộ với publish Kafka — toàn bộ state (window count, EWMA baseline) đã nằm
trong Kafka Streams state store + changelog topic, tự phục hồi khi restart, nên không có
dual-write risk giữa 2 datastore để cần outbox giải quyết.

## Consequences

- **Được**: phát hiện spike trong vòng 1 chu kỳ window (6h mặc định) thay vì phải đợi batch
  3:00 AM hàng ngày của ADR-0005; logic tách biệt hoàn toàn khỏi request path WebFlux — service
  này crash/chậm không ảnh hưởng `apps/backend`, và ngược lại.
- **Đánh đổi**: thêm 1 service Java độc lập cần tự vận hành — state dir riêng cho RocksDB, thêm
  internal changelog/repartition topic trên cluster Kafka dùng chung, exactly-once cần
  transaction coordinator (thêm độ trễ commit, không miễn phí).
- Ngưỡng mặc định (window 6h, alpha 0.3, z-score 3.0, min-count 5) là điểm khởi đầu hợp lý dựa
  trên phân tích thuật toán, **chưa qua kiểm chứng với dữ liệu production thật** — cần tinh chỉnh
  khi có đủ lịch sử mention thật để đánh giá tỷ lệ false-positive/false-negative.
- Tách `trend-detector` khỏi profile `vector` có nghĩa là 3 profile Kafka-consumer opt-in
  (`vector`, `crawl`, `trends`) độc lập nhau — bật/tắt riêng lẻ được, nhưng người vận hành local
  cần nhớ bật cả `trends` (không tự động theo `vector`) mới thấy `trend.spikes` chảy tới
  `TrendSpikeAlertDispatcher`.
