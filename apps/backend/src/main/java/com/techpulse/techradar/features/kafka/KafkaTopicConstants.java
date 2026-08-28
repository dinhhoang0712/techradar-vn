package com.techpulse.techradar.features.kafka;

/**
 * Constant Kafka topic names used by the TechRadar Spring Kafka integration.
 */
public final class KafkaTopicConstants {

    public static final String RAW_ARTICLES = "raw_articles";
    public static final String RAW_JOBS = "raw_jobs";
    public static final String EXTRACTED_ARTICLES = "extracted_articles";
    public static final String EXTRACTED_JOBS = "extracted_jobs";
    public static final String ARTICLE_VECTORS = "article_vectors";
    public static final String JOB_VECTORS = "job_vectors";

    /** Domain event: a technology crossed the trend-growth threshold (radar ETL → notifications). */
    public static final String TREND_ALERTS = "trend.alerts";

    /** Domain event: a technology mention/job-posting count spiked (services/trend-detector → notifications). */
    public static final String TREND_SPIKES = "trend.spikes";

    /** Domain event: a brand-new job posting was ingested (Kafka writer → notifications). */
    public static final String JOB_MATCH_ALERTS = "job.match.alerts";

    /** Domain event: a user's top recommended next skill is growing fast (roadmap weekly scan → notifications). */
    public static final String ROADMAP_ALERTS = "roadmap.alerts";

    private KafkaTopicConstants() {
        // Constants only
    }
}
