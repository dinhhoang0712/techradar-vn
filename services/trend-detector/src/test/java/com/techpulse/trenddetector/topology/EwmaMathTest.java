package com.techpulse.trenddetector.topology;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Pure unit tests of the EWMA formula itself — no Kafka Streams objects at all, no
 * ProcessorContext, no state store. Values are hand-computed in each test so a broken formula
 * fails loudly rather than just "matching whatever the code already does".
 * <p>
 * The z-score is scored against the PRIOR (pre-update) stddev — see the note on
 * {@link EwmaMath#update}. That is what makes these expected values simple exact fractions
 * (diff / priorStddev) instead of needing hand-computed irrational square roots.
 */
class EwmaMathTest {

    private static final double DELTA = 1e-9;

    @Test
    void update_withStableHistory_scoresAgainstPriorStddev() {
        // alpha=0.3, priorMean=10, priorStddev=1 (priorVar=1), x=11
        // zScore = (11-10)/1 = 1.0
        // incr = 0.3*1 = 0.3, newMean = 10.3
        // newVar = 0.7 * (1 + 1*0.3) = 0.7 * 1.3 = 0.91
        EwmaMath.Result result = EwmaMath.update(0.3, 10.0, 1.0, 11);

        assertEquals(1.0, result.zScore(), DELTA);
        assertEquals(10.3, result.newMean(), DELTA);
        assertEquals(0.91, result.newVar(), DELTA);
        assertTrue(result.zScore() < 3.0, "a +1 move on a stddev=1 baseline should not read as a 3-sigma spike");
    }

    @Test
    void update_withLargeJumpOffStablePriorVariance_producesHighZScore() {
        // alpha=0.3, priorMean=5, priorStddev=1 (priorVar=1), x=40 -> an obvious spike
        // zScore = (40-5)/1 = 35.0  -- clears any reasonable threshold, as a real spike should
        // incr = 0.3*35 = 10.5, newMean = 15.5
        // newVar = 0.7 * (1 + 35*10.5) = 0.7 * 368.5 = 257.95  (inflates a lot -- this is exactly
        // why the NEXT window's z-score must not be computed from this newVar; see EwmaMath docs)
        EwmaMath.Result result = EwmaMath.update(0.3, 5.0, 1.0, 40);

        assertEquals(35.0, result.zScore(), DELTA);
        assertEquals(15.5, result.newMean(), DELTA);
        assertEquals(257.95, result.newVar(), DELTA);
    }

    @Test
    void update_withZeroPriorVarianceAndHigherValue_returnsLargeSentinel() {
        // A perfectly flat history (priorVar=0) followed by ANY increase is, in a strict z-score
        // sense, unboundedly anomalous (division by a zero stddev) -- the sentinel stands in for
        // "infinitely anomalous" rather than skipping detection on a technology that has never
        // once varied before.
        EwmaMath.Result result = EwmaMath.update(0.3, 5.0, 0.0, 6);

        assertEquals(EwmaMath.LARGE_Z_SENTINEL, result.zScore(), DELTA);
    }

    @Test
    void update_withZeroPriorVarianceAndEqualValue_returnsZeroZScore() {
        EwmaMath.Result result = EwmaMath.update(0.3, 5.0, 0.0, 5);

        assertEquals(0.0, result.zScore(), DELTA);
        assertEquals(5.0, result.newMean(), DELTA);
        assertEquals(0.0, result.newVar(), DELTA);
    }

    @Test
    void update_withZeroPriorVarianceAndLowerValue_returnsZeroZScore() {
        // x < priorMean: the sentinel only applies to x > priorMean (this detector only cares
        // about upward spikes); a dip against a flat history is scored 0, not flagged.
        EwmaMath.Result result = EwmaMath.update(0.3, 5.0, 0.0, 3);

        assertEquals(0.0, result.zScore(), DELTA);
    }

    @Test
    void update_withNegativeDiff_returnsNegativeZScore() {
        // A drop is never a "spike" -- isSpike in SpikeDetectionProcessor requires
        // zScore >= threshold, and a negative zScore can never satisfy that, by construction.
        EwmaMath.Result result = EwmaMath.update(0.3, 10.0, 4.0, 6);

        assertEquals(-2.0, result.zScore(), DELTA); // (6-10)/sqrt(4) = -4/2 = -2
    }
}
