package com.techpulse.trenddetector.topology;

/**
 * Pure EWMA mean/variance update + z-score, extracted out of {@link SpikeDetectionProcessor} so
 * the formula itself can be unit-tested without any Kafka Streams objects (no ProcessorContext,
 * no state store — just numbers in, numbers out).
 */
final class EwmaMath {

    /** Stand-in z-score when the baseline has zero variance but the new value differs from the
     *  mean — a true division-by-zero z-score is undefined, but such a jump is unambiguously
     *  anomalous, so treat it as "obviously past any real threshold" rather than skipping it. */
    static final double LARGE_Z_SENTINEL = 1_000_000.0;

    private EwmaMath() {
    }

    record Result(double newMean, double newVar, double zScore) {
    }

    /**
     * One EWMA update step. {@code priorMean}/{@code priorVar} are the baseline BEFORE this
     * observation.
     * <p>
     * The z-score MUST be computed against the prior (pre-update) standard deviation, not the
     * post-update one: {@code newVar} always absorbs this same observation's {@code diff} via
     * {@code alpha * diff^2}, so a z-score computed from {@code newVar} is mathematically capped
     * around {@code 1/sqrt(alpha*(1-alpha))} (~2.18 at alpha=0.3) no matter how large the spike
     * is — the very act of updating the baseline with the anomaly inflates the variance enough to
     * mask it, so the configured threshold (3.0 by default) could never fire. Scoring against the
     * prior stddev — "how anomalous is this relative to what we knew before seeing it" — is the
     * standard EWMA-based anomaly-detection approach and doesn't have that self-masking problem.
     */
    static Result update(double alpha, double priorMean, double priorVar, long x) {
        double diff = x - priorMean;
        double priorStddev = Math.sqrt(priorVar);
        double zScore = priorStddev > 0 ? diff / priorStddev : (x > priorMean ? LARGE_Z_SENTINEL : 0.0);

        double incr = alpha * diff;
        double newMean = priorMean + incr;
        double newVar = (1 - alpha) * (priorVar + diff * incr);
        return new Result(newMean, newVar, zScore);
    }
}
