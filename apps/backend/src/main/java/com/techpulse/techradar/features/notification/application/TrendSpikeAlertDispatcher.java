package com.techpulse.techradar.features.notification.application;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.techpulse.techradar.features.kafka.KafkaTopicConstants;
import com.techpulse.techradar.features.notification.domain.TrendSubscriber;
import com.techpulse.techradar.features.notification.event.TrendSpikeAlertEvent;
import com.techpulse.techradar.features.notification.ports.NotificationRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;
import reactor.core.publisher.Mono;

/**
 * Consumes {@code trend.spikes} domain events (real-time EWMA/z-score anomalies published by
 * {@code services/trend-detector}, see docs/adr/0012-realtime-trend-detection-kafka-streams.md)
 * and fans them out to the same subscriber list as {@link TrendAlertDispatcher}'s monthly
 * {@code trend.alerts} (users who list the technology in their profile) — a spike is still about
 * that technology, so no separate subscription concept is needed.
 * <p>
 * Unlike {@link TrendAlertDispatcher}, this does NOT call ai-rag-core's {@code /summarize} to
 * enrich the body with a narrative: spikes can recur every window (as often as every few hours)
 * while a grounded narrative call costs a real LLM request, so doing that here would multiply
 * LLM cost by every window a technology stays hot — the bare stat is enough for a real-time ping.
 */
@Slf4j
@Component
@RequiredArgsConstructor
public class TrendSpikeAlertDispatcher {

    private static final String SOURCE_ARTICLE = "ARTICLE";

    private final NotificationRepository repository;
    private final AlertDeliveryDispatcher alertDeliveryDispatcher;
    private final ObjectMapper objectMapper;

    @KafkaListener(topics = KafkaTopicConstants.TREND_SPIKES, groupId = "notification-dispatcher")
    public void onTrendSpike(ConsumerRecord<String, String> record) {
        try {
            TrendSpikeAlertEvent event = objectMapper.readValue(record.value(), TrendSpikeAlertEvent.class);
            String title = "Đột biến xu hướng: " + event.getTechnology();
            String body = String.format(
                    "%s vừa tăng đột biến trong %s: %d lượt nhắc trong khung giờ vừa qua " +
                    "(mức trung bình gần đây: %.1f, z-score %.1f). Xem chi tiết trên trang Radar.",
                    event.getTechnology(), sourceLabel(event.getSourceType()), event.getCurrentCount(),
                    event.getBaselineMean(), event.getZScore());

            long delivered = repository.findTrendSubscribers(event.getTechnology())
                    .flatMap(sub -> dispatch(sub, title, body).thenReturn(1))
                    .count()
                    .blockOptional()
                    .orElse(0L);
            log.info("Trend spike '{}' (z-score {}) dispatched to {} subscriber(s)",
                    event.getTechnology(), event.getZScore(), delivered);
        } catch (Exception e) {
            log.error("Failed to dispatch trend spike alert: {}", record.value(), e);
        }
    }

    private static String sourceLabel(String sourceType) {
        return SOURCE_ARTICLE.equals(sourceType) ? "bài viết" : "tin tuyển dụng";
    }

    private Mono<Void> dispatch(TrendSubscriber sub, String title, String body) {
        return alertDeliveryDispatcher.dispatch(sub.userId(), "TREND_SPIKE_ALERT", title, body, "/radar",
                sub.notifyInapp(), sub.notifyEmail(), sub.email());
    }
}
