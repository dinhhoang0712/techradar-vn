from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Kafka
    kafka_bootstrap_servers: str = "localhost:9092"

    # MinIO (S3-compatible Bronze/Silver storage)
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin123"
    minio_secure: bool = False
    bronze_bucket: str = "techradar-bronze"

    # PostgreSQL (Silver catalog + Gold analytics)
    postgres_dsn: str = "postgresql://postgres:postgres@localhost:5432/techradar"

    # Neo4j (Gold Knowledge Graph)
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_username: str = "neo4j"
    neo4j_password: str = "password"

    # ai-rag-core (embed trigger)
    rag_base_url: str = "http://localhost:8000"
    embed_secret: str = "changeme"
    internal_api_token: str = "techradar-internal-secret"

    # ml-clustering (retrain trigger)
    ml_clustering_base_url: str = "http://localhost:8001"

    # Shared LLM configuration; provider/model/key are resolved from the root .env.
    llm_provider: str = "openai"
    llm_model: str = "gpt-6.2-sol"
    llm_api_key: str = ""
    llm_max_output_tokens: int = 1024

    # Scheduler cron (hour, minute in Asia/Ho_Chi_Minh)
    article_sync_hour: int = 0
    article_sync_minute: int = 0
    job_sync_hour: int = 0
    job_sync_minute: int = 30
    gold_etl_hour: int = 1
    gold_etl_minute: int = 0
    embed_trigger_hour: int = 2
    embed_trigger_minute: int = 0
    neo4j_enricher_hour: int = 3
    neo4j_enricher_minute: int = 0
    tech_dedup_hour: int = 3
    tech_dedup_minute: int = 30
    # Clustering retrain: chạy sau neo4j_enricher (6 AM), mỗi tuần Chủ nhật
    clustering_retrain_hour: int = 6
    clustering_retrain_minute: int = 0
    clustering_retrain_day_of_week: str = "sun"
    # job_retrain_clustering poll GET /pipeline/status mỗi khoảng này (giây) cho tới khi
    # pipeline xong hoặc hết clustering_retrain_max_wait_s, để biết kết quả THẬT (không
    # chỉ "đã trigger thành công") trước khi ghi dp_pipeline_runs.
    clustering_retrain_poll_interval_s: int = 30
    clustering_retrain_max_wait_s: int = 7200

    # Dev: chạy tất cả jobs ngay khi start (seed initial data)
    run_jobs_on_start: bool = False

    # Redis (kênh admin trigger job thủ công — xem common/job_trigger_listener.py)
    redis_url: str = "redis://localhost:6379"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
