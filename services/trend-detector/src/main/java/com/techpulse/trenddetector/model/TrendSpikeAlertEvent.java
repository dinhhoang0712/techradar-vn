package com.techpulse.trenddetector.model;

import com.fasterxml.jackson.annotation.JsonProperty;

import java.time.OffsetDateTime;

/**
 * Published to Kafka topic {@code trend.spikes} when a technology mention/job-posting spike is
 * detected. MUST stay field-for-field identical to its mirror class in apps/backend:
 * features/notification/event/TrendSpikeAlertEvent.java — that is what
 * TrendSpikeAlertDispatcher deserializes this event into (snake_case wire format, matches the
 * global Jackson naming strategy on both sides).
 * <p>
 * {@code zScore}'s accessors are explicitly {@code @JsonProperty("z_score")}: Jackson's bean
 * property naming treats two leading uppercase letters as "already an acronym" and does not
 * lowercase them (the same rule that keeps {@code getURL()} as {@code "URL"}, not {@code "uRL"}),
 * so {@code getZScore()} resolves to property name {@code "ZScore"} — and the snake_case
 * strategy does not insert an underscore between two consecutive uppercase letters either, so
 * that becomes {@code "zscore"}, not {@code "z_score"}. Verified against a live broker in
 * TrendDetectorEndToEndIT; every other field's plain camelCase getter is unaffected.
 */
public class TrendSpikeAlertEvent {

    private String technology;
    private String sourceType;
    private OffsetDateTime windowStart;
    private OffsetDateTime windowEnd;
    private long currentCount;
    private double baselineMean;
    private double baselineStdDev;
    private double zScore;

    public TrendSpikeAlertEvent() {
    }

    public TrendSpikeAlertEvent(String technology, String sourceType, OffsetDateTime windowStart,
                                 OffsetDateTime windowEnd, long currentCount, double baselineMean,
                                 double baselineStdDev, double zScore) {
        this.technology = technology;
        this.sourceType = sourceType;
        this.windowStart = windowStart;
        this.windowEnd = windowEnd;
        this.currentCount = currentCount;
        this.baselineMean = baselineMean;
        this.baselineStdDev = baselineStdDev;
        this.zScore = zScore;
    }

    public String getTechnology() {
        return technology;
    }

    public void setTechnology(String technology) {
        this.technology = technology;
    }

    public String getSourceType() {
        return sourceType;
    }

    public void setSourceType(String sourceType) {
        this.sourceType = sourceType;
    }

    public OffsetDateTime getWindowStart() {
        return windowStart;
    }

    public void setWindowStart(OffsetDateTime windowStart) {
        this.windowStart = windowStart;
    }

    public OffsetDateTime getWindowEnd() {
        return windowEnd;
    }

    public void setWindowEnd(OffsetDateTime windowEnd) {
        this.windowEnd = windowEnd;
    }

    public long getCurrentCount() {
        return currentCount;
    }

    public void setCurrentCount(long currentCount) {
        this.currentCount = currentCount;
    }

    public double getBaselineMean() {
        return baselineMean;
    }

    public void setBaselineMean(double baselineMean) {
        this.baselineMean = baselineMean;
    }

    public double getBaselineStdDev() {
        return baselineStdDev;
    }

    public void setBaselineStdDev(double baselineStdDev) {
        this.baselineStdDev = baselineStdDev;
    }

    @JsonProperty("z_score")
    public double getZScore() {
        return zScore;
    }

    @JsonProperty("z_score")
    public void setZScore(double zScore) {
        this.zScore = zScore;
    }
}
