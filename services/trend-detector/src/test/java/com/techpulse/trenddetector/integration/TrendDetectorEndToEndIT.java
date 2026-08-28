package com.techpulse.trenddetector.integration;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.PropertyNamingStrategies;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import com.techpulse.trenddetector.config.AppConfig;
import com.techpulse.trenddetector.topology.TrendDetectionTopology;
import org.apache.kafka.clients.admin.Admin;
import org.apache.kafka.clients.admin.AdminClientConfig;
import org.apache.kafka.clients.admin.NewTopic;
import org.apache.kafka.clients.consumer.ConsumerConfig;
import org.apache.kafka.clients.consumer.ConsumerRecords;
import org.apache.kafka.clients.consumer.KafkaConsumer;
import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.clients.producer.ProducerConfig;
import org.apache.kafka.clients.producer.ProducerRecord;
import org.apache.kafka.common.serialization.StringDeserializer;
import org.apache.kafka.common.serialization.StringSerializer;
import org.apache.kafka.streams.KafkaStreams;
import org.apache.kafka.streams.StreamsConfig;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.kafka.KafkaContainer;
import org.testcontainers.utility.DockerImageName;

import java.time.Duration;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.UUID;
import java.util.concurrent.ExecutionException;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.fail;

/**
 * One end-to-end test against a REAL Kafka broker (Testcontainers) — proves the wiring (topology
 * + serdes + topic config) actually works together, not another pass at the windowing/spike
 * scenarios already covered exhaustively by TopologyTestDriver in TrendDetectionTopologyTest.
 * Runs only under {@code mvn verify} (maven-failsafe-plugin), not the fast {@code mvn test}.
 */
@Testcontainers
class TrendDetectorEndToEndIT {

    @Container
    private static final KafkaContainer KAFKA = new KafkaContainer(
            DockerImageName.parse("apache/kafka:3.7.0")); // matches docker-compose.yml's broker image

    private static final ObjectMapper MAPPER = new ObjectMapper()
            .registerModule(new JavaTimeModule())
            .setPropertyNamingStrategy(PropertyNamingStrategies.SNAKE_CASE)
            .configure(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES, false);

    private static KafkaStreams streams;
    private static AppConfig config;

    @BeforeAll
    static void startTopology() throws Exception {
        String bootstrap = KAFKA.getBootstrapServers();
        createTopics(bootstrap, "extracted_articles", "extracted_jobs", "trend.spikes");

        config = new AppConfig(bootstrap, "trend-detector-it",
                "extracted_articles", "extracted_jobs", "trend.spikes",
                1000, 200, // 1s tumbling window, 200ms grace -- fast for a test
                0.3, 3, 3.0, 5L, Long.MAX_VALUE,
                "unused", 1, 8090);

        Properties props = new Properties();
        props.put(StreamsConfig.APPLICATION_ID_CONFIG, config.applicationId());
        props.put(StreamsConfig.BOOTSTRAP_SERVERS_CONFIG, config.bootstrapServers());
        props.put(StreamsConfig.STATE_DIR_CONFIG, "target/kafka-streams-it-state-" + UUID.randomUUID());
        // No EXACTLY_ONCE_V2/REPLICATION_FACTOR overrides here: this is a single-broker
        // Testcontainers instance and this test only needs to prove the topology wiring works,
        // not re-verify exactly-once semantics (that's a broker/production concern, not topology
        // logic TopologyTestDriver or this test can meaningfully assert on).
        streams = new KafkaStreams(TrendDetectionTopology.build(config), props);
        streams.start();
        waitUntilRunning();
    }

    @AfterAll
    static void stopTopology() {
        if (streams != null) {
            streams.close(Duration.ofSeconds(10));
        }
    }

    @Test
    @Timeout(60)
    void syntheticBurst_producesASpikeAlertOnTheRealBroker() throws Exception {
        Properties producerProps = new Properties();
        producerProps.put(ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, config.bootstrapServers());
        producerProps.put(ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());
        producerProps.put(ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());

        try (KafkaProducer<String, String> producer = new KafkaProducer<>(producerProps)) {
            // Windows 0-2: flat baseline (count=5) for "Elixir", one event per window with the
            // tech name repeated to represent the count (matches TrendDetectionTopologyTest's
            // convention). Windows are 1s wide -- space events comfortably inside each one.
            for (int w = 0; w < 3; w++) {
                send(producer, "extracted_articles", articleJson(w * 1000L + 200, "Elixir", 5));
            }
            // Window 3: an obvious spike.
            send(producer, "extracted_articles", articleJson(3 * 1000L + 200, "Elixir", 40));
            // Flush past window 3's end+grace (4000+200) to force suppression to release it.
            send(producer, "extracted_articles", articleJson(3 * 1000L + 1000 + 200 + 50, "Elixir", 1));
        }

        Properties consumerProps = new Properties();
        consumerProps.put(ConsumerConfig.BOOTSTRAP_SERVERS_CONFIG, config.bootstrapServers());
        consumerProps.put(ConsumerConfig.GROUP_ID_CONFIG, "trend-detector-it-consumer");
        consumerProps.put(ConsumerConfig.KEY_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        consumerProps.put(ConsumerConfig.VALUE_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        consumerProps.put(ConsumerConfig.AUTO_OFFSET_RESET_CONFIG, "earliest");

        try (KafkaConsumer<String, String> consumer = new KafkaConsumer<>(consumerProps)) {
            consumer.subscribe(List.of(config.outputTopic()));
            long deadline = System.currentTimeMillis() + 45_000;
            while (System.currentTimeMillis() < deadline) {
                ConsumerRecords<String, String> records = consumer.poll(Duration.ofSeconds(2));
                for (var record : records) {
                    Map<?, ?> event = MAPPER.readValue(record.value(), Map.class);
                    assertEquals("Elixir", event.get("technology"));
                    assertEquals("ARTICLE", event.get("source_type"));
                    assertEquals(40, ((Number) event.get("current_count")).intValue());
                    assertFalse(((Number) event.get("z_score")).doubleValue() < 3.0);
                    return; // found the alert -- test passes
                }
            }
        }
        fail("No TrendSpikeAlertEvent landed on trend.spikes within the deadline");
    }

    private static void send(KafkaProducer<String, String> producer, String topic, String json)
            throws ExecutionException, InterruptedException {
        producer.send(new ProducerRecord<>(topic, UUID.randomUUID().toString(), json)).get();
    }

    private static String articleJson(long offsetMs, String tech, int repeat) {
        OffsetDateTime crawledAt = OffsetDateTime.ofInstant(Instant.ofEpochMilli(offsetMs), ZoneOffset.UTC);
        StringBuilder techArray = new StringBuilder("[");
        for (int i = 0; i < repeat; i++) {
            if (i > 0) {
                techArray.append(",");
            }
            techArray.append('"').append(tech).append('"');
        }
        techArray.append("]");
        return """
                {"message_type":"article","source_platform":"IT_TEST","crawled_at":"%s",
                 "data":{"title":"t","publish_date":"2026-01-01","content":"c","source_url":"u",
                         "entities":{"TECH":%s}}}
                """.formatted(crawledAt, techArray);
    }

    private static void createTopics(String bootstrap, String... topics) throws Exception {
        Properties adminProps = new Properties();
        adminProps.put(AdminClientConfig.BOOTSTRAP_SERVERS_CONFIG, bootstrap);
        try (Admin admin = Admin.create(adminProps)) {
            List<NewTopic> newTopics = List.of(topics).stream()
                    .map(t -> new NewTopic(t, 1, (short) 1))
                    .toList();
            admin.createTopics(newTopics).all().get();
        }
    }

    private static void waitUntilRunning() throws InterruptedException {
        long deadline = System.currentTimeMillis() + 30_000;
        while (streams.state() != KafkaStreams.State.RUNNING) {
            if (System.currentTimeMillis() > deadline) {
                fail("KafkaStreams did not reach RUNNING within 30s (state=" + streams.state() + ")");
            }
            Thread.sleep(200);
        }
    }
}
