package com.techpulse.trenddetector;

import com.techpulse.trenddetector.config.AppConfig;
import com.techpulse.trenddetector.health.HealthServer;
import com.techpulse.trenddetector.topology.TrendDetectionTopology;
import org.apache.kafka.streams.KafkaStreams;
import org.apache.kafka.streams.StreamsConfig;
import org.apache.kafka.streams.Topology;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.Properties;
import java.util.concurrent.CountDownLatch;

public final class Main {

    private static final Logger log = LoggerFactory.getLogger(Main.class);

    public static void main(String[] args) throws Exception {
        AppConfig config = AppConfig.fromEnv();
        log.info("Starting trend-detector: bootstrap={} applicationId={} windowSizeMs={} zScoreThreshold={}",
                config.bootstrapServers(), config.applicationId(), config.windowSizeMs(), config.spikeZScoreThreshold());

        Topology topology = TrendDetectionTopology.build(config);
        KafkaStreams streams = new KafkaStreams(topology, streamsProperties(config));

        streams.setUncaughtExceptionHandler(throwable -> {
            log.error("Uncaught Kafka Streams exception — replacing this stream thread", throwable);
            return org.apache.kafka.streams.errors.StreamsUncaughtExceptionHandler.StreamThreadExceptionResponse.REPLACE_THREAD;
        });

        HealthServer healthServer = new HealthServer(config.healthPort(), streams);
        healthServer.start();

        CountDownLatch shutdownLatch = new CountDownLatch(1);
        Runtime.getRuntime().addShutdownHook(new Thread(() -> {
            log.info("Shutting down trend-detector");
            healthServer.stop();
            streams.close();
            shutdownLatch.countDown();
        }, "shutdown-hook"));

        streams.start();
        shutdownLatch.await();
    }

    private static Properties streamsProperties(AppConfig config) {
        Properties props = new Properties();
        props.put(StreamsConfig.APPLICATION_ID_CONFIG, config.applicationId());
        props.put(StreamsConfig.BOOTSTRAP_SERVERS_CONFIG, config.bootstrapServers());
        props.put(StreamsConfig.STATE_DIR_CONFIG, config.stateDir());
        props.put(StreamsConfig.NUM_STREAM_THREADS_CONFIG, config.numStreamThreads());
        // Direct, hands-on exercise of exactly-once semantics for this stream/state-store
        // pipeline (learning goal, see docs/adr/0012-realtime-trend-detection-kafka-streams.md).
        props.put(StreamsConfig.PROCESSING_GUARANTEE_CONFIG, StreamsConfig.EXACTLY_ONCE_V2);
        // Kafka Streams' own internal changelog/repartition topics would otherwise default to
        // the broker's default.replication.factor; pin to 1 to match this single-broker cluster.
        props.put(StreamsConfig.REPLICATION_FACTOR_CONFIG, 1);
        return props;
    }

    private Main() {
    }
}
