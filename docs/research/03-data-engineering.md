# 03 — Data Engineering

## Nguồn và ingest

Crawler trong `services/crawler` gồm các nguồn tin công nghệ và tuyển dụng (ví dụ ICTNews, VNExpress, Viblo, GitHub, TopCV, ITviec, TopDev, JobsGO, VietnamWorks). `run_all.py` điều phối crawler; `CrawlerKafkaProducer` phát `raw_articles` và `raw_jobs`. Một số crawler có fallback CSV/JSON khi Kafka không sẵn sàng. Không suy ra tần suất crawl từ source name; lịch và trigger nằm trong `run_all.py`, Redis listener và Compose.

## Các bước dữ liệu

```mermaid
flowchart LR
  C[Crawler] -->|raw_articles/raw_jobs| K[Kafka]
  K --> BW[Bronze writer]
  BW -->|gzip JSON| M[(MinIO)]
  BW --> BC[(Postgres: bronze catalog)]
  K --> NLP[Spring Kafka extractor]
  NLP -->|extracted_articles/extracted_jobs| K
  K --> SP[Silver processor]
  SP -->|dedup, quality, canonical tech| S[(Postgres: processed Silver)]
  S --> AS[Article sync]
  S --> JS[Job/company sync]
  AS --> G[(Neo4j Graph)]
  JS --> G
  G --> EN[Enricher]
  G --> ETL[Analytics ETL]
  ETL --> A[(Postgres analytics)]
```

## Bronze

`data-platform/bronze/writer.py` consume raw topics bằng consumer group riêng; serialize message thành gzip JSON ở đường dẫn phân vùng theo loại/source/ngày trong MinIO và ghi metadata vào `dp_bronze_catalog`. ID dựa trên MD5 của source URL và catalog insert dùng `ON CONFLICT DO NOTHING`. Commit Kafka xảy ra sau ghi object/catalog. Raw object được mô tả là immutable trong module.

## Silver

`data-platform/silver/processor.py` xử lý raw lẫn extracted topics. Nó chuẩn hóa technology qua alias cache, tính content hash/quality, bỏ trang lỗi crawler và ghi `dp_processed_articles`/`dp_processed_jobs`, có chống trùng theo URL và near-duplicate checks. Có rủi ro thứ tự: nếu bản raw được xử lý trước bản extracted cùng URL, `ON CONFLICT (source_url) DO NOTHING` có thể khiến entity enrichment sau không cập nhật bản ghi. Đây là suy luận từ code path, chưa xác minh với Kafka runtime.

## Gold và analytics

Các job `neo4j_article_sync.py` và `neo4j_job_sync.py` đọc Silver, dùng `MERGE` để ghi Article/Job/Company/Technology/Skill và relationships. Article sync còn bổ sung technology bằng keyword matching. `neo4j_enricher.py` tạo `USES`, `RELATED_TO`, đếm mention và cập nhật trend score/category. `pg_etl.py` đưa analytics từ graph về PostgreSQL. `scheduler.py` khai báo lịch; lịch cấu hình không chứng minh đã chạy trong môi trường hiện tại.

## Chất lượng và giới hạn

- Có alias canonicalization, URL/content dedup, quality score và lọc trang bị chặn.
- Graph health audit và cleanup jobs tồn tại; không chạy audit mới trong nghiên cứu này.
- Keyword extraction bổ sung là heuristic, không phải NER model.
- Kafka retries/commit, MinIO write và DB transaction là các ranh giới lỗi cần được kiểm tra bằng runtime/integration test.
- Không đọc `.env`, không chạy migration/job, không đánh giá độ đầy đủ của dữ liệu ngoài artifact đã lưu.

## Căn cứ

`services/crawler/{run_all.py,kafka_producer.py,*}.py`; `data-platform/bronze/writer.py`; `data-platform/silver/{processor.py,deduplicator.py}`; `data-platform/gold/{neo4j_article_sync.py,neo4j_job_sync.py,neo4j_enricher.py,pg_etl.py}`; `data-platform/scheduler/{scheduler.py,jobs.py}`.
