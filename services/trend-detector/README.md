# trend-detector

Standalone Kafka Streams service: tumbling-window mention/job-posting counting + EWMA/z-score
spike detection over `extracted_articles`/`extracted_jobs`, publishing to `trend.spikes` (consumed
by `apps/backend`'s `TrendSpikeAlertDispatcher`). Design rationale, formula, and trade-offs are in
[`docs/adr/0012-realtime-trend-detection-kafka-streams.md`](../../docs/adr/0012-realtime-trend-detection-kafka-streams.md).

## Build & test

```bash
mvn test      # fast: TopologyTestDriver + pure EwmaMath unit tests, no Docker needed
mvn verify    # also runs TrendDetectorEndToEndIT against a real Testcontainers Kafka broker
```

## Local end-to-end run

1. Start the stack with the `trends` profile (and `crawl` if you want real crawled data instead of
   synthetic messages):

   ```bash
   docker compose --profile trends up -d --build
   ```

2. For fast local iteration, override the window/grace so you don't wait for the 6h default:

   ```bash
   TREND_DETECTOR_WINDOW_SIZE_MS=60000 TREND_DETECTOR_WINDOW_GRACE_MS=5000 \
     docker compose --profile trends up -d --build trend-detector
   ```

3. Publish a synthetic burst of `extracted_articles` messages for one technology (enough messages,
   across enough windows, for the count to statistically clear the z-score threshold once a
   baseline exists — see `EwmaMathTest`/`TrendDetectionTopologyTest` for concrete count sequences
   that do/don't spike):

   ```bash
   docker compose exec kafka /opt/kafka/bin/kafka-console-producer.sh \
     --topic extracted_articles --bootstrap-server localhost:9092
   ```
   Paste one JSON line per Enter, e.g.:
   ```json
   {"message_type":"article","source_platform":"manual","crawled_at":"2026-01-01T00:00:00Z","data":{"title":"t","publish_date":"2026-01-01","content":"c","source_url":"u","entities":{"TECH":["Rust","Rust","Rust","Rust","Rust"]}}}
   ```

4. Watch the detector log the forwarded alert:

   ```bash
   docker compose logs -f trend-detector
   ```

5. Confirm the event landed on `trend.spikes`:

   ```bash
   docker compose exec kafka /opt/kafka/bin/kafka-console-consumer.sh \
     --topic trend.spikes --from-beginning --bootstrap-server localhost:9092
   ```

6. Confirm delivery end-to-end: `spring-api` logs `"Trend spike '<tech>' ... dispatched to N
   subscriber(s)"`, and:

   ```sql
   SELECT * FROM notification WHERE type = 'TREND_SPIKE_ALERT' ORDER BY created_at DESC LIMIT 5;
   ```
   or watch it arrive live via `GET /api/v1/notifications/stream` (SSE) as a subscribed user.

## Health check

`GET http://localhost:8090/health` returns `200` iff the `KafkaStreams` instance is `RUNNING`
(what the docker-compose healthcheck polls), `503` otherwise.

## Config

All tunables are env vars read once at startup (`AppConfig.fromEnv()`) — see the table in the ADR
for the full list and defaults (window size/grace, EWMA alpha, z-score threshold, min-count floor,
alert staleness cutoff, Kafka topics, state dir).
