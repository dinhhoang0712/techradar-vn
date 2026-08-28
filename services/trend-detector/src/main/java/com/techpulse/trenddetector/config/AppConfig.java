package com.techpulse.trenddetector.config;

/**
 * Typed snapshot of this service's env-var configuration. Read once at startup ({@link #fromEnv()});
 * everything downstream (topology, processor) takes an {@code AppConfig} rather than reading env
 * vars itself, so tests can construct arbitrary configs without touching the process environment.
 */
public record AppConfig(
        String bootstrapServers,
        String applicationId,
        String inputArticlesTopic,
        String inputJobsTopic,
        String outputTopic,
        long windowSizeMs,
        long windowGraceMs,
        double ewmaAlpha,
        int baselineMinWindows,
        double spikeZScoreThreshold,
        long spikeMinCount,
        long alertMaxStalenessMs,
        String stateDir,
        int numStreamThreads,
        int healthPort) {

    public static AppConfig fromEnv() {
        return new AppConfig(
                env("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092"),
                env("TREND_DETECTOR_APPLICATION_ID", "trend-detector"),
                env("TREND_DETECTOR_INPUT_ARTICLES_TOPIC", "extracted_articles"),
                env("TREND_DETECTOR_INPUT_JOBS_TOPIC", "extracted_jobs"),
                env("TREND_DETECTOR_OUTPUT_TOPIC", "trend.spikes"),
                longEnv("TREND_DETECTOR_WINDOW_SIZE_MS", 21_600_000L),
                longEnv("TREND_DETECTOR_WINDOW_GRACE_MS", 900_000L),
                doubleEnv("TREND_DETECTOR_EWMA_ALPHA", 0.3),
                intEnv("TREND_DETECTOR_BASELINE_MIN_WINDOWS", 3),
                doubleEnv("TREND_DETECTOR_SPIKE_ZSCORE_THRESHOLD", 3.0),
                longEnv("TREND_DETECTOR_SPIKE_MIN_COUNT", 5L),
                longEnv("TREND_DETECTOR_ALERT_MAX_STALENESS_MS", 86_400_000L),
                env("TREND_DETECTOR_STATE_DIR", "/var/lib/kafka-streams/trend-detector"),
                intEnv("TREND_DETECTOR_NUM_STREAM_THREADS", 1),
                intEnv("TREND_DETECTOR_HEALTH_PORT", 8090));
    }

    private static String env(String key, String fallback) {
        String v = System.getenv(key);
        return (v == null || v.isBlank()) ? fallback : v;
    }

    private static long longEnv(String key, long fallback) {
        String v = System.getenv(key);
        return (v == null || v.isBlank()) ? fallback : Long.parseLong(v.trim());
    }

    private static int intEnv(String key, int fallback) {
        String v = System.getenv(key);
        return (v == null || v.isBlank()) ? fallback : Integer.parseInt(v.trim());
    }

    private static double doubleEnv(String key, double fallback) {
        String v = System.getenv(key);
        return (v == null || v.isBlank()) ? fallback : Double.parseDouble(v.trim());
    }
}
