package com.techpulse.techradar.features.notification.application;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import com.techpulse.techradar.features.notification.domain.TrendSubscriber;
import com.techpulse.techradar.features.notification.event.TrendSpikeAlertEvent;
import com.techpulse.techradar.features.notification.ports.NotificationRepository;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

import java.time.OffsetDateTime;
import java.util.UUID;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyBoolean;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class TrendSpikeAlertDispatcherTest {

    @Mock
    private NotificationRepository repository;

    @Mock
    private AlertDeliveryDispatcher alertDeliveryDispatcher;

    private final ObjectMapper objectMapper = new ObjectMapper().registerModule(new JavaTimeModule());

    private TrendSpikeAlertDispatcher dispatcher;

    @BeforeEach
    void setUp() {
        dispatcher = new TrendSpikeAlertDispatcher(repository, alertDeliveryDispatcher, objectMapper);
    }

    private ConsumerRecord<String, String> record(TrendSpikeAlertEvent event) throws Exception {
        return new ConsumerRecord<>("trend.spikes", 0, 0L, "key", objectMapper.writeValueAsString(event));
    }

    @Test
    void onTrendSpike_dispatchesArticleSpikeToTrendSubscribers() throws Exception {
        TrendSpikeAlertEvent event = new TrendSpikeAlertEvent("Rust", "ARTICLE",
                OffsetDateTime.parse("2026-08-24T00:00:00Z"), OffsetDateTime.parse("2026-08-24T06:00:00Z"),
                42, 6.5, 2.1, 4.7);
        UUID userId = UUID.randomUUID();
        when(repository.findTrendSubscribers("Rust")).thenReturn(Flux.just(
                new TrendSubscriber(userId, "dev@example.com", true, false)));
        when(alertDeliveryDispatcher.dispatch(any(), any(), any(), any(), any(), anyBoolean(), anyBoolean(), any()))
                .thenReturn(Mono.empty());

        dispatcher.onTrendSpike(record(event));

        verify(alertDeliveryDispatcher).dispatch(eq(userId), eq("TREND_SPIKE_ALERT"),
                eq("Đột biến xu hướng: Rust"),
                eq("Rust vừa tăng đột biến trong bài viết: 42 lượt nhắc trong khung giờ vừa qua " +
                        "(mức trung bình gần đây: 6.5, z-score 4.7). Xem chi tiết trên trang Radar."),
                eq("/radar"), eq(true), eq(false), eq("dev@example.com"));
    }

    @Test
    void onTrendSpike_labelsJobSourceTypeDifferentlyFromArticle() throws Exception {
        TrendSpikeAlertEvent event = new TrendSpikeAlertEvent("Zig", "JOB",
                OffsetDateTime.parse("2026-08-24T00:00:00Z"), OffsetDateTime.parse("2026-08-24T06:00:00Z"),
                7, 1.2, 0.8, 3.5);
        when(repository.findTrendSubscribers("Zig")).thenReturn(Flux.just(
                new TrendSubscriber(UUID.randomUUID(), "dev@example.com", true, false)));
        when(alertDeliveryDispatcher.dispatch(any(), any(), any(), any(), any(), anyBoolean(), anyBoolean(), any()))
                .thenReturn(Mono.empty());

        dispatcher.onTrendSpike(record(event));

        verify(alertDeliveryDispatcher).dispatch(any(), eq("TREND_SPIKE_ALERT"), any(),
                eq("Zig vừa tăng đột biến trong tin tuyển dụng: 7 lượt nhắc trong khung giờ vừa qua " +
                        "(mức trung bình gần đây: 1.2, z-score 3.5). Xem chi tiết trên trang Radar."),
                eq("/radar"), eq(true), eq(false), eq("dev@example.com"));
    }

    @Test
    void onTrendSpike_dispatchesToEverySubscriber() throws Exception {
        TrendSpikeAlertEvent event = new TrendSpikeAlertEvent("Go", "ARTICLE",
                OffsetDateTime.parse("2026-08-24T00:00:00Z"), OffsetDateTime.parse("2026-08-24T06:00:00Z"),
                15, 3.0, 1.0, 5.0);
        when(repository.findTrendSubscribers("Go")).thenReturn(Flux.just(
                new TrendSubscriber(UUID.randomUUID(), "a@example.com", true, false),
                new TrendSubscriber(UUID.randomUUID(), "b@example.com", true, false),
                new TrendSubscriber(UUID.randomUUID(), "c@example.com", true, false)));
        when(alertDeliveryDispatcher.dispatch(any(), any(), any(), any(), any(), anyBoolean(), anyBoolean(), any()))
                .thenReturn(Mono.empty());

        dispatcher.onTrendSpike(record(event));

        verify(alertDeliveryDispatcher, times(3))
                .dispatch(any(), eq("TREND_SPIKE_ALERT"), any(), any(), any(), anyBoolean(), anyBoolean(), any());
    }

    @Test
    void onTrendSpike_swallowsMalformedPayload() {
        ConsumerRecord<String, String> badRecord = new ConsumerRecord<>("trend.spikes", 0, 0L, "key", "not json");

        dispatcher.onTrendSpike(badRecord);
        // No exception propagates; repository/dispatcher are never reached for a malformed payload.
    }
}
