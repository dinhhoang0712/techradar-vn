package com.techpulse.techradar.features.notification.event;

import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.OffsetDateTime;

/**
 * Domain event published to Kafka ({@code trend.spikes}) by {@code services/trend-detector} when
 * a technology's mention/job-posting count in one tumbling window is an EWMA/z-score anomaly
 * versus its own recent baseline — see docs/adr/0012-realtime-trend-detection-kafka-streams.md.
 * MUST stay field-for-field identical to its mirror class in trend-detector:
 * {@code com.techpulse.trenddetector.model.TrendSpikeAlertEvent} (snake_case wire format, matches
 * the global Jackson naming strategy on both sides — see {@code JsonSerde} there).
 * <p>
 * {@code zScore} needs an explicit {@code @JsonProperty("z_score")}: Jackson treats two leading
 * uppercase letters in a getter name as "already an acronym" and won't lowercase them (the same
 * rule that keeps {@code getURL()} resolving to property {@code "URL"}, not {@code "uRL"}), so
 * Lombok's generated {@code getZScore()}/{@code setZScore()} resolve to property name
 * {@code "ZScore"} — and the snake_case strategy doesn't insert an underscore between two
 * consecutive uppercase letters either, so that becomes {@code "zscore"}, not {@code "z_score"}.
 * Every other field's plain camelCase getter is unaffected. Confirmed against a live broker via
 * trend-detector's TrendDetectorEndToEndIT.
 */
@Data
@NoArgsConstructor
@AllArgsConstructor
public class TrendSpikeAlertEvent {
    private String technology;
    private String sourceType;
    private OffsetDateTime windowStart;
    private OffsetDateTime windowEnd;
    private long currentCount;
    private double baselineMean;
    private double baselineStdDev;
    @JsonProperty("z_score")
    private double zScore;
}
