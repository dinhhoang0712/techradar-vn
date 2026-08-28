package com.techpulse.trenddetector.topology;

import com.techpulse.trenddetector.config.AppConfig;
import com.techpulse.trenddetector.model.ExtractedArticleEvent;
import com.techpulse.trenddetector.model.ExtractedJobEvent;
import com.techpulse.trenddetector.model.TrendSpikeAlertEvent;
import com.techpulse.trenddetector.serde.JsonSerde;
import org.apache.kafka.common.serialization.Serdes;
import org.apache.kafka.streams.StreamsConfig;
import org.apache.kafka.streams.TestInputTopic;
import org.apache.kafka.streams.TestOutputTopic;
import org.apache.kafka.streams.Topology;
import org.apache.kafka.streams.TopologyTestDriver;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import java.util.Properties;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * TopologyTestDriver scenarios for {@link TrendDetectionTopology} — in-memory, no broker. Window
 * boundaries in Kafka Streams' {@code TimeWindows} are epoch-aligned (start = floor(ts / size) *
 * size), so {@link #BASE_MS} is chosen as an exact multiple of {@link #WINDOW_SIZE_MS} to keep
 * every test's window membership predictable by construction.
 */
class TrendDetectionTopologyTest {

    private static final long WINDOW_SIZE_MS = 1000;
    private static final long GRACE_MS = 200;
    private static final long BASE_MS = 1_000_000; // multiple of WINDOW_SIZE_MS

    private TopologyTestDriver driver;

    @AfterEach
    void tearDown() {
        if (driver != null) {
            driver.close();
        }
    }

    // ---- scenario 1: normal volume, no spike --------------------------------------------------

    @Test
    void normalVolume_flatCounts_neverAlert() {
        setUp(config(WINDOW_SIZE_MS, GRACE_MS, Long.MAX_VALUE));
        TestInputTopic<String, ExtractedArticleEvent> articles = articlesTopic();
        TestOutputTopic<String, TrendSpikeAlertEvent> spikes = spikesTopic();

        // Five windows of an identical count=5 for "Python": diff is 0 every time after the
        // first, so zScore stays 0 throughout -- the simplest possible "definitely no spike" case.
        for (int w = 0; w < 5; w++) {
            articles.pipeInput("k" + w, article(instant(w * WINDOW_SIZE_MS + 500), rep("Python", 5)));
        }
        closeWindow(articles, 5); // flush past the 5th window's end+grace

        assertTrue(spikes.readKeyValuesToList().isEmpty());
    }

    // ---- scenario 2: spike above threshold ----------------------------------------------------

    @Test
    void spikeAboveThreshold_alertsOnlyOnTheSpikeWindow() {
        setUp(config(WINDOW_SIZE_MS, GRACE_MS, Long.MAX_VALUE));
        TestInputTopic<String, ExtractedArticleEvent> articles = articlesTopic();
        TestOutputTopic<String, TrendSpikeAlertEvent> spikes = spikesTopic();

        // Windows 0-2 build a mildly-varying baseline (5, 4, 6); window 3 is an obvious spike.
        int[] counts = {5, 4, 6, 40};
        for (int w = 0; w < counts.length; w++) {
            articles.pipeInput("k" + w, article(instant(w * WINDOW_SIZE_MS + 500), rep("Rust", counts[w])));
        }
        closeWindow(articles, counts.length);

        List<TrendSpikeAlertEvent> alerts = spikes.readKeyValuesToList().stream().map(kv -> kv.value).toList();
        assertEquals(1, alerts.size(), "exactly one alert, for the spike window only");
        TrendSpikeAlertEvent alert = alerts.get(0);
        assertEquals("Rust", alert.getTechnology());
        assertEquals("ARTICLE", alert.getSourceType());
        assertEquals(40, alert.getCurrentCount());
        assertTrue(alert.getZScore() >= 3.0, "z-score must clear the configured threshold");
    }

    // ---- scenario 3: spike below threshold ----------------------------------------------------

    @Test
    void spikeBelowThreshold_moderateBump_noAlert() {
        setUp(config(WINDOW_SIZE_MS, GRACE_MS, Long.MAX_VALUE));
        TestInputTopic<String, ExtractedArticleEvent> articles = articlesTopic();
        TestOutputTopic<String, TrendSpikeAlertEvent> spikes = spikesTopic();

        // Same baseline shape as the spike test, but window 3 only bumps to 7 (not 40) -- stays
        // under the z-score threshold.
        int[] counts = {5, 4, 6, 7};
        for (int w = 0; w < counts.length; w++) {
            articles.pipeInput("k" + w, article(instant(w * WINDOW_SIZE_MS + 500), rep("Go", counts[w])));
        }
        closeWindow(articles, counts.length);

        assertTrue(spikes.readKeyValuesToList().isEmpty());
    }

    // ---- scenario 3b: absolute min-count floor -------------------------------------------------

    @Test
    void minCountFloor_blocksAnAlertEvenWithSentinelZScore() {
        setUp(config(WINDOW_SIZE_MS, GRACE_MS, Long.MAX_VALUE));
        TestInputTopic<String, ExtractedArticleEvent> articles = articlesTopic();
        TestOutputTopic<String, TrendSpikeAlertEvent> spikes = spikesTopic();

        // A perfectly flat baseline (1,1,1) followed by ANY increase produces the
        // LARGE_Z_SENTINEL z-score (see EwmaMathTest) -- window 3's count=2 would otherwise
        // qualify as a "spike" many times over, but 2 < spikeMinCount(5) must still block it.
        int[] counts = {1, 1, 1, 2};
        for (int w = 0; w < counts.length; w++) {
            articles.pipeInput("k" + w, article(instant(w * WINDOW_SIZE_MS + 500), rep("Elixir", counts[w])));
        }
        closeWindow(articles, counts.length);

        assertTrue(spikes.readKeyValuesToList().isEmpty(), "min-count floor must block this despite a huge z-score");
    }

    // ---- scenario 4: cold start -----------------------------------------------------------------

    @Test
    void coldStart_firstWindowEverNeverAlerts_regardlessOfCount() {
        setUp(config(WINDOW_SIZE_MS, GRACE_MS, Long.MAX_VALUE));
        TestInputTopic<String, ExtractedArticleEvent> articles = articlesTopic();
        TestOutputTopic<String, TrendSpikeAlertEvent> spikes = spikesTopic();

        // A technology's very first window, count=50 -- looks extreme, but there is no baseline
        // yet to be anomalous against (hadBaseline=false gates isSpike entirely).
        articles.pipeInput("k0", article(instant(500), rep("Cobol", 50)));
        closeWindow(articles, 1);

        assertTrue(spikes.readKeyValuesToList().isEmpty());
    }

    // ---- scenario 5: windowing/grace mechanics --------------------------------------------------

    @Test
    void lateArrivalWithinGrace_isCounted_pastGraceArrival_isDropped() {
        setUp(config(WINDOW_SIZE_MS, GRACE_MS, Long.MAX_VALUE));
        TestInputTopic<String, ExtractedArticleEvent> articles = articlesTopic();
        TestOutputTopic<String, TrendSpikeAlertEvent> spikes = spikesTopic();

        // Windows 0-2 establish a flat baseline (count=5 each) for "Swift", closed one at a time
        // by the next window's own event advancing stream time past the prior window's grace.
        for (int w = 0; w < 3; w++) {
            articles.pipeInput("base" + w, article(instant(w * WINDOW_SIZE_MS + 500), rep("Swift", 5)));
        }
        // Window 3 = [3000,4000): five events at t=3500, then a sixth, OUT-OF-ORDER but still
        // within [3000,4000), piped at t=3050 -- arrives late in processing order but well before
        // window 3's grace expires, so it must still be counted (total becomes 6).
        articles.pipeInput("w3-main", article(instant(3 * WINDOW_SIZE_MS + 500), rep("Swift", 5)));
        articles.pipeInput("w3-late-in-grace", article(instant(3 * WINDOW_SIZE_MS + 50), rep("Swift", 1)));
        // Close window 3: flush (unrelated key, so as not to pollute Swift's own counts/baseline)
        // with a timestamp just past its grace deadline (4000+200) to advance the shared
        // per-node stream-time clock that governs when Swift's window 3 gets suppress-released.
        articles.pipeInput("flush3", article(instant(3 * WINDOW_SIZE_MS + WINDOW_SIZE_MS + GRACE_MS + 1), rep("__FLUSH__", 1)));

        // Flat baseline (mean=5,var=0) + window-3 count=6 (> mean) => LARGE_Z_SENTINEL, and
        // 6 >= spikeMinCount(5) -- this alert firing at all, with currentCount=6, is the proof
        // the "late within grace" record was included (had it been dropped, count would be 5,
        // equal to the flat mean, and diff=0 would never alert).
        List<TrendSpikeAlertEvent> afterLateInGrace = spikes.readKeyValuesToList().stream().map(kv -> kv.value).toList();
        assertEquals(1, afterLateInGrace.size());
        assertEquals(6, afterLateInGrace.get(0).getCurrentCount());

        // Now pipe a record for window 3's range (t=3600) AFTER stream time has already passed
        // its grace deadline -- must be silently dropped (window 3 already closed), so it must
        // NOT produce a second alert/emission for window 3.
        articles.pipeInput("w3-too-late", article(instant(3 * WINDOW_SIZE_MS + 600), rep("Swift", 100)));
        // Advance time again so anything that *did* get counted would have a chance to flush.
        articles.pipeInput("flush3b", article(instant(3 * WINDOW_SIZE_MS + 2 * WINDOW_SIZE_MS + GRACE_MS + 1), rep("__FLUSH__", 1)));

        List<TrendSpikeAlertEvent> afterPastGrace = spikes.readKeyValuesToList().stream().map(kv -> kv.value).toList();
        assertTrue(afterPastGrace.isEmpty(), "a too-late record for an already-closed window must be dropped, not re-emitted");
    }

    // ---- scenario 6: staleness guard on first-boot replay --------------------------------------

    @Test
    void stalenessGuard_suppressesEmission_butStillUpdatesBaseline() {
        long maxStalenessMs = 500;
        setUp(config(WINDOW_SIZE_MS, GRACE_MS, maxStalenessMs));
        TestInputTopic<String, ExtractedArticleEvent> articles = articlesTopic();
        TestOutputTopic<String, TrendSpikeAlertEvent> spikes = spikesTopic();

        // Windows 0-2: flat baseline (count=5) for "Kotlin".
        for (int w = 0; w < 3; w++) {
            articles.pipeInput("base" + w, article(instant(w * WINDOW_SIZE_MS + 500), rep("Kotlin", 5)));
        }
        // Window 3 = [3000,4000): a huge, otherwise-qualifying spike (count=40).
        articles.pipeInput("spike", article(instant(3 * WINDOW_SIZE_MS + 500), rep("Kotlin", 40)));

        // Jump far into the future -- a clean, window-aligned timestamp chosen so the gap to
        // window 3's end (4000) is WAY beyond maxStalenessMs. "__FLUSH__" (not "Kotlin") so it
        // doesn't perturb Kotlin's own counts; it only needs to advance the shared stream-time
        // clock that governs when window 3 gets suppress-released.
        long farStart = 200_000; // clean multiple of WINDOW_SIZE_MS, far past window 3
        articles.pipeInput("flush-far", article(instant(farStart + 100), rep("__FLUSH__", 1)));
        // At release time, streamTime=farStart+100=200100, window3End=4000 -> staleness=196100,
        // far past maxStalenessMs(500) -> SpikeDetectionProcessor.isFresh() must return false.

        assertTrue(spikes.readKeyValuesToList().isEmpty(), "a stale (replayed) spike window must not emit an alert");

        // Prove the baseline WAS updated anyway: fire a fresh spike in a NEW window
        // [farStart,farStart+1000) and inspect its alert's reported baselineMean -- it must
        // already reflect having silently absorbed the count=40 window above (i.e. be far above
        // the original ~5 baseline), even though that window never alerted. Note the silently-
        // absorbed window3 already pushed priorVar way up (~257, since its own EWMA update
        // absorbed that same jump) -- count=100 here (not just a mild bump) is needed to clear
        // the z-score threshold against that now-widened variance.
        articles.pipeInput("fresh", article(instant(farStart + 300), rep("Kotlin", 100)));
        // Release this new window with a SMALL gap past its own grace deadline
        // (farStart+1000+200=201200) so staleness stays well under maxStalenessMs(500) this time.
        articles.pipeInput("flush-fresh", article(instant(farStart + WINDOW_SIZE_MS + GRACE_MS + 50), rep("__FLUSH__", 1)));

        List<TrendSpikeAlertEvent> alerts = spikes.readKeyValuesToList().stream().map(kv -> kv.value).toList();
        assertEquals(1, alerts.size(), "the fresh follow-up window should alert (not stale this time)");
        assertTrue(alerts.get(0).getBaselineMean() > 10.0,
                "baselineMean must already reflect the earlier count=40 window even though that window never alerted: was "
                        + alerts.get(0).getBaselineMean());
    }

    // ---- scenario 7: multi-technology independence ----------------------------------------------

    @Test
    void multiTechnologyIndependence_onlyTheSpikingTechAlerts() {
        setUp(config(WINDOW_SIZE_MS, GRACE_MS, Long.MAX_VALUE));
        TestInputTopic<String, ExtractedArticleEvent> articles = articlesTopic();
        TestOutputTopic<String, TrendSpikeAlertEvent> spikes = spikesTopic();

        int[] javaCounts = {5, 4, 6, 40}; // spikes
        int[] tsCounts = {5, 4, 6, 7}; // does not spike
        for (int w = 0; w < 4; w++) {
            long ts = w * WINDOW_SIZE_MS + 500;
            List<String> techs = new ArrayList<>();
            techs.addAll(rep("Java", javaCounts[w]));
            techs.addAll(rep("TypeScript", tsCounts[w]));
            articles.pipeInput("k" + w, article(instant(ts), techs));
        }
        closeWindow(articles, 4);

        List<TrendSpikeAlertEvent> alerts = spikes.readKeyValuesToList().stream().map(kv -> kv.value).toList();
        assertEquals(1, alerts.size());
        assertEquals("Java", alerts.get(0).getTechnology());
    }

    // ---- scenario 8: article vs job independence -------------------------------------------------

    @Test
    void articleAndJobCounts_areIndependentPerSourceType() {
        setUp(config(WINDOW_SIZE_MS, GRACE_MS, Long.MAX_VALUE));
        TestInputTopic<String, ExtractedArticleEvent> articles = articlesTopic();
        TestInputTopic<String, ExtractedJobEvent> jobs = jobsTopic();
        TestOutputTopic<String, TrendSpikeAlertEvent> spikes = spikesTopic();

        // Same technology name ("Elm") spikes in ARTICLE mentions but stays flat in JOB postings
        // -- separate EWMA state per (technology, sourceType) must keep these from mixing.
        int[] articleCounts = {5, 4, 6, 40};
        int[] jobCounts = {5, 5, 5, 5};
        for (int w = 0; w < 4; w++) {
            long ts = w * WINDOW_SIZE_MS + 500;
            articles.pipeInput("a" + w, article(instant(ts), rep("Elm", articleCounts[w])));
            jobs.pipeInput("j" + w, job(instant(ts), rep("Elm", jobCounts[w])));
        }
        closeWindow(articles, 4);
        closeJobsWindow(jobs, 4);

        List<TrendSpikeAlertEvent> alerts = spikes.readKeyValuesToList().stream().map(kv -> kv.value).toList();
        assertEquals(1, alerts.size());
        assertEquals("ARTICLE", alerts.get(0).getSourceType());
        assertEquals(40, alerts.get(0).getCurrentCount());
    }

    // ---- fixtures --------------------------------------------------------------------------------

    private void setUp(AppConfig config) {
        Topology topology = TrendDetectionTopology.build(config);
        Properties props = new Properties();
        props.put(StreamsConfig.APPLICATION_ID_CONFIG, "trend-detector-test");
        props.put(StreamsConfig.BOOTSTRAP_SERVERS_CONFIG, "dummy:9092");
        driver = new TopologyTestDriver(topology, props);
        this.config = config;
    }

    private AppConfig config;

    private static AppConfig config(long windowSizeMs, long graceMs, long maxStalenessMs) {
        return new AppConfig(
                "dummy:9092", "trend-detector-test",
                "extracted_articles", "extracted_jobs", "trend.spikes",
                windowSizeMs, graceMs,
                0.3, 3, 3.0, 5L, maxStalenessMs,
                "unused-in-tests", 1, 8090);
    }

    private TestInputTopic<String, ExtractedArticleEvent> articlesTopic() {
        return driver.createInputTopic(config.inputArticlesTopic(),
                Serdes.String().serializer(), JsonSerde.of(ExtractedArticleEvent.class).serializer());
    }

    private TestInputTopic<String, ExtractedJobEvent> jobsTopic() {
        return driver.createInputTopic(config.inputJobsTopic(),
                Serdes.String().serializer(), JsonSerde.of(ExtractedJobEvent.class).serializer());
    }

    private TestOutputTopic<String, TrendSpikeAlertEvent> spikesTopic() {
        return driver.createOutputTopic(config.outputTopic(),
                Serdes.String().deserializer(), JsonSerde.of(TrendSpikeAlertEvent.class).deserializer());
    }

    /** Pipes one more (ignored-tech-count) record far enough past {@code afterWindows} windows'
     *  end+grace to force everything up to that point to close/suppress-emit. */
    private void closeWindow(TestInputTopic<String, ExtractedArticleEvent> topic, int afterWindows) {
        long flushTs = afterWindows * WINDOW_SIZE_MS + WINDOW_SIZE_MS + GRACE_MS + 1;
        topic.pipeInput("flush", article(instant(flushTs), rep("__FLUSH__", 1)));
    }

    /** Same as {@link #closeWindow(TestInputTopic, int)} but for the jobs input topic. */
    private void closeJobsWindow(TestInputTopic<String, ExtractedJobEvent> topic, int afterWindows) {
        long flushTs = afterWindows * WINDOW_SIZE_MS + WINDOW_SIZE_MS + GRACE_MS + 1;
        topic.pipeInput("flush", job(instant(flushTs), rep("__FLUSH__", 1)));
    }

    private static Instant instant(long offsetMs) {
        return Instant.ofEpochMilli(BASE_MS + offsetMs);
    }

    private static List<String> rep(String tech, int times) {
        List<String> list = new ArrayList<>();
        for (int i = 0; i < times; i++) {
            list.add(tech);
        }
        return list;
    }

    private static ExtractedArticleEvent article(Instant crawledAt, List<String> techs) {
        ExtractedArticleEvent event = new ExtractedArticleEvent();
        event.setCrawledAt(OffsetDateTime.ofInstant(crawledAt, ZoneOffset.UTC));
        ExtractedArticleEvent.Data data = new ExtractedArticleEvent.Data();
        ExtractedArticleEvent.Entities entities = new ExtractedArticleEvent.Entities();
        entities.setTech(techs);
        data.setEntities(entities);
        event.setData(data);
        return event;
    }

    private static ExtractedJobEvent job(Instant crawledAt, List<String> techs) {
        ExtractedJobEvent event = new ExtractedJobEvent();
        event.setCrawledAt(OffsetDateTime.ofInstant(crawledAt, ZoneOffset.UTC));
        ExtractedJobEvent.Data data = new ExtractedJobEvent.Data();
        data.setTechnologies(techs);
        event.setData(data);
        return event;
    }
}
