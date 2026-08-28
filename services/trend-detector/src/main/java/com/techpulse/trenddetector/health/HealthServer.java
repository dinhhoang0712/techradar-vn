package com.techpulse.trenddetector.health;

import com.sun.net.httpserver.HttpServer;
import org.apache.kafka.streams.KafkaStreams;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;

/**
 * Minimal {@code GET /health} endpoint (JDK's built-in HttpServer — no framework needed for one
 * route) backing the docker-compose healthcheck: returns 200 iff the KafkaStreams instance is
 * RUNNING, 503 otherwise (starting up, rebalancing, or dead).
 */
public class HealthServer {

    private static final Logger log = LoggerFactory.getLogger(HealthServer.class);

    private final HttpServer server;

    public HealthServer(int port, KafkaStreams streams) throws IOException {
        server = HttpServer.create(new InetSocketAddress(port), 0);
        server.createContext("/health", exchange -> {
            boolean healthy = streams.state() == KafkaStreams.State.RUNNING;
            byte[] body = streams.state().toString().getBytes(StandardCharsets.UTF_8);
            exchange.sendResponseHeaders(healthy ? 200 : 503, body.length);
            try (OutputStream os = exchange.getResponseBody()) {
                os.write(body);
            }
        });
        server.setExecutor(null);
    }

    public void start() {
        server.start();
        log.info("Health server listening on port {}", server.getAddress().getPort());
    }

    public void stop() {
        server.stop(0);
    }
}
