package com.techpulse.trenddetector.topology;

import com.techpulse.trenddetector.config.AppConfig;
import com.techpulse.trenddetector.model.ExtractedArticleEvent;
import com.techpulse.trenddetector.model.ExtractedJobEvent;
import com.techpulse.trenddetector.model.TrendSpikeAlertEvent;
import com.techpulse.trenddetector.serde.CrawledAtTimestampExtractor;
import com.techpulse.trenddetector.serde.JsonSerde;
import org.apache.kafka.common.serialization.Serdes;
import org.apache.kafka.common.utils.Bytes;
import org.apache.kafka.streams.KeyValue;
import org.apache.kafka.streams.StreamsBuilder;
import org.apache.kafka.streams.Topology;
import org.apache.kafka.streams.kstream.Consumed;
import org.apache.kafka.streams.kstream.Grouped;
import org.apache.kafka.streams.kstream.KStream;
import org.apache.kafka.streams.kstream.Materialized;
import org.apache.kafka.streams.kstream.Produced;
import org.apache.kafka.streams.kstream.Suppressed;
import org.apache.kafka.streams.kstream.TimeWindows;
import org.apache.kafka.streams.kstream.Windowed;
import org.apache.kafka.streams.state.Stores;
import org.apache.kafka.streams.state.WindowStore;

import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * Pure {@code (AppConfig) -> Topology} builder — no I/O, no side effects, so the whole shape can
 * be exercised with TopologyTestDriver. Mirrors apps/backend's TechAnalyticsTransformer's
 * "logic separate from wiring" style.
 * <p>
 * Shape (one branch per source topic, sharing the detection logic):
 * <pre>
 * extracted_articles/extracted_jobs
 *   -> flatMap: one (technology, 1) record per mentioned tech        [changes the key -> Kafka
 *                                                                      Streams auto-creates an
 *                                                                      internal repartition topic]
 *   -> groupByKey -> tumbling window count (changelog-backed state store)
 *   -> suppress(untilWindowCloses)   [required: without this, count() emits on every input record]
 *   -> SpikeDetectionProcessor (EWMA/z-score against a second changelog-backed state store)
 *   -> trend.spikes (only on a confirmed spike)
 * </pre>
 */
public final class TrendDetectionTopology {

    static final String EWMA_STORE_NAME = SpikeDetectionProcessor.STORE_NAME;

    private TrendDetectionTopology() {
    }

    public static Topology build(AppConfig config) {
        StreamsBuilder builder = new StreamsBuilder();

        builder.addStateStore(Stores.keyValueStoreBuilder(
                        Stores.persistentKeyValueStore(EWMA_STORE_NAME),
                        Serdes.String(), JsonSerde.of(EwmaState.class))
                .withLoggingEnabled(Map.of()));

        KStream<String, TrendSpikeAlertEvent> articleSpikes = windowedCounts(
                builder, config, config.inputArticlesTopic(), "articles", ExtractedArticleEvent.class,
                TrendDetectionTopology::techNamesOfArticle)
                .process(() -> new SpikeDetectionProcessor(config, "ARTICLE"), EWMA_STORE_NAME);

        KStream<String, TrendSpikeAlertEvent> jobSpikes = windowedCounts(
                builder, config, config.inputJobsTopic(), "jobs", ExtractedJobEvent.class,
                TrendDetectionTopology::techNamesOfJob)
                .process(() -> new SpikeDetectionProcessor(config, "JOB"), EWMA_STORE_NAME);

        articleSpikes.merge(jobSpikes)
                .to(config.outputTopic(), Produced.with(Serdes.String(), JsonSerde.of(TrendSpikeAlertEvent.class)));

        return builder.build();
    }

    /** Reads {@code topic}, explodes each record into (technology, 1) pairs, and returns the
     *  per-technology mention count for each closed tumbling window. */
    private static <T> KStream<Windowed<String>, Long> windowedCounts(
            StreamsBuilder builder, AppConfig config, String topic, String storeNameSuffix,
            Class<T> type, Function<T, List<String>> techNamesOf) {
        return builder
                .stream(topic, Consumed.with(Serdes.String(), JsonSerde.of(type))
                        .withTimestampExtractor(new CrawledAtTimestampExtractor()))
                .flatMap((key, value) -> techNamesOf.apply(value).stream()
                        .filter(tech -> tech != null && !tech.isBlank())
                        .map(tech -> KeyValue.pair(tech.strip(), 1L))
                        .collect(Collectors.toList()))
                .groupByKey(Grouped.with(Serdes.String(), Serdes.Long()))
                .windowedBy(TimeWindows.ofSizeAndGrace(
                        Duration.ofMillis(config.windowSizeMs()), Duration.ofMillis(config.windowGraceMs())))
                .count(Materialized.<String, Long, WindowStore<Bytes, byte[]>>as("tech-mention-window-store-" + storeNameSuffix)
                        .withLoggingEnabled(Map.of()))
                .suppress(Suppressed.untilWindowCloses(Suppressed.BufferConfig.unbounded()))
                .toStream();
    }

    private static List<String> techNamesOfArticle(ExtractedArticleEvent event) {
        if (event.getData() == null || event.getData().getEntities() == null
                || event.getData().getEntities().getTech() == null) {
            return List.of();
        }
        return event.getData().getEntities().getTech();
    }

    private static List<String> techNamesOfJob(ExtractedJobEvent event) {
        if (event.getData() == null || event.getData().getTechnologies() == null) {
            return List.of();
        }
        return event.getData().getTechnologies();
    }
}
