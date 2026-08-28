package com.techpulse.trenddetector.topology;

import com.techpulse.trenddetector.config.AppConfig;
import com.techpulse.trenddetector.model.TrendSpikeAlertEvent;
import org.apache.kafka.streams.kstream.Windowed;
import org.apache.kafka.streams.processor.api.Processor;
import org.apache.kafka.streams.processor.api.ProcessorContext;
import org.apache.kafka.streams.processor.api.Record;
import org.apache.kafka.streams.state.KeyValueStore;

import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;

/**
 * Per-(technology, sourceType) EWMA mean/variance -> z-score anomaly detection over closed
 * tumbling-window mention counts (input: {@code KStream<Windowed<String>, Long>}, one record per
 * closed window per technology; output: an alert record keyed by plain technology name, emitted
 * only when a spike is confirmed).
 * <p>
 * Formula (on each closed-window count {@code x_t}) — see {@link EwmaMath} for why the z-score
 * is scored against the PRIOR (pre-update) standard deviation, not the post-update one:
 * <pre>
 * if windowsSeen == 0:
 *     emaMean = x_t; emaVar = 0                      // cold start: seed baseline, no score yet
 * else:
 *     priorStddev = sqrt(emaVar)
 *     zScore  = priorStddev &gt; 0 ? (x_t - emaMean) / priorStddev : (x_t &gt; emaMean ? LARGE_Z_SENTINEL : 0)
 *     diff    = x_t - emaMean
 *     incr    = alpha * diff
 *     emaMean = emaMean + incr
 *     emaVar  = (1 - alpha) * (emaVar + diff * incr)  // standard EWMA variance update, for next time
 * </pre>
 * An alert fires only once the baseline has seen at least {@code baselineMinWindows} windows
 * (cold-start guard), {@code zScore >= spikeZScoreThreshold} ("3-sigma" by default),
 * {@code x_t >= spikeMinCount} (absolute floor so 1-&gt;2 mentions can't "spike" at sparse-data
 * scale), and the window isn't older than {@code alertMaxStalenessMs} relative to stream time
 * (suppresses alert emission on first-boot topic replay while still letting the replay warm the
 * baseline for free).
 */
public class SpikeDetectionProcessor implements Processor<Windowed<String>, Long, String, TrendSpikeAlertEvent> {

    static final String STORE_NAME = "ewma-baseline-store";

    private final AppConfig config;
    private final String sourceType;

    private ProcessorContext<String, TrendSpikeAlertEvent> context;
    private KeyValueStore<String, EwmaState> store;

    public SpikeDetectionProcessor(AppConfig config, String sourceType) {
        this.config = config;
        this.sourceType = sourceType;
    }

    @Override
    public void init(ProcessorContext<String, TrendSpikeAlertEvent> context) {
        this.context = context;
        this.store = context.getStateStore(STORE_NAME);
    }

    @Override
    public void process(Record<Windowed<String>, Long> record) {
        String technology = record.key().key();
        long count = record.value();
        Instant windowStart = record.key().window().startTime();
        Instant windowEnd = record.key().window().endTime();
        String stateKey = technology + "|" + sourceType;

        EwmaState state = store.get(stateKey);
        boolean hadBaseline = state != null && state.getWindowsSeen() > 0;
        if (state == null) {
            state = new EwmaState(technology, sourceType, 0.0, 0.0, 0);
        }

        double zScore = 0.0;
        if (hadBaseline) {
            EwmaMath.Result result = EwmaMath.update(config.ewmaAlpha(), state.getEmaMean(), state.getEmaVar(), count);
            zScore = result.zScore();
            state.setEmaMean(result.newMean());
            state.setEmaVar(result.newVar());
        } else {
            state.setEmaMean(count);
            state.setEmaVar(0.0);
        }
        state.setWindowsSeen(state.getWindowsSeen() + 1);
        store.put(stateKey, state);

        boolean isSpike = hadBaseline
                && state.getWindowsSeen() >= config.baselineMinWindows()
                && zScore >= config.spikeZScoreThreshold()
                && count >= config.spikeMinCount()
                && isFresh(windowEnd);

        if (isSpike) {
            TrendSpikeAlertEvent event = new TrendSpikeAlertEvent(technology, sourceType,
                    OffsetDateTime.ofInstant(windowStart, ZoneOffset.UTC),
                    OffsetDateTime.ofInstant(windowEnd, ZoneOffset.UTC),
                    count, state.getEmaMean(), Math.sqrt(state.getEmaVar()), zScore);
            context.forward(new Record<>(technology, event, record.timestamp()));
        }
    }

    private boolean isFresh(Instant windowEnd) {
        long streamTimeMs = context.currentStreamTimeMs();
        return (streamTimeMs - windowEnd.toEpochMilli()) <= config.alertMaxStalenessMs();
    }
}
