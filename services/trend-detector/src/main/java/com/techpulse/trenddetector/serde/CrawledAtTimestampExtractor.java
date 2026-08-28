package com.techpulse.trenddetector.serde;

import com.techpulse.trenddetector.model.ExtractedArticleEvent;
import com.techpulse.trenddetector.model.ExtractedJobEvent;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.streams.processor.TimestampExtractor;

import java.time.OffsetDateTime;

/**
 * Extracts event time from the record's {@code crawled_at} field — set by the Java extraction
 * pipeline, always present and reliable — rather than Kafka Streams' default (consume-time) or
 * the message's free-text {@code publish_date}, which would require duplicating
 * apps/backend's FlexibleDateParser multi-format wrangling in this service.
 */
public class CrawledAtTimestampExtractor implements TimestampExtractor {

    @Override
    public long extract(ConsumerRecord<Object, Object> record, long partitionTime) {
        OffsetDateTime crawledAt = crawledAtOf(record.value());
        if (crawledAt != null) {
            return crawledAt.toInstant().toEpochMilli();
        }
        // A record with no parseable crawled_at falls back to the partition's last-known
        // timestamp (or wall-clock for the very first record) rather than throwing — matches
        // Kafka Streams' own fallback-extractor convention without dropping the record.
        return partitionTime >= 0 ? partitionTime : System.currentTimeMillis();
    }

    private static OffsetDateTime crawledAtOf(Object value) {
        if (value instanceof ExtractedArticleEvent article) {
            return article.getCrawledAt();
        }
        if (value instanceof ExtractedJobEvent job) {
            return job.getCrawledAt();
        }
        return null;
    }
}
