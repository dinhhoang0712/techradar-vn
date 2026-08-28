package com.techpulse.trenddetector.model;

import com.fasterxml.jackson.annotation.JsonProperty;

import java.time.OffsetDateTime;

/**
 * Minimal mirror of apps/backend's wire shape for {@code extracted_articles} — only the fields
 * this service needs (crawled_at for event time, data.entities.TECH for mention counting).
 * Deserialized leniently (unknown properties ignored, see JsonSerde) so the full upstream shape
 * (message_type, source_platform, data.title/publish_date/content/source_url, ...) can evolve
 * without breaking this service. See apps/backend/.../features/kafka/event/ExtractedArticle.java,
 * ExtractedArticleData.java and Entities.java for the full shape this must stay compatible with.
 */
public class ExtractedArticleEvent {

    private OffsetDateTime crawledAt;
    private Data data;

    public OffsetDateTime getCrawledAt() {
        return crawledAt;
    }

    public void setCrawledAt(OffsetDateTime crawledAt) {
        this.crawledAt = crawledAt;
    }

    public Data getData() {
        return data;
    }

    public void setData(Data data) {
        this.data = data;
    }

    public static class Data {
        private Entities entities;

        public Entities getEntities() {
            return entities;
        }

        public void setEntities(Entities entities) {
            this.entities = entities;
        }
    }

    public static class Entities {
        /** Explicit override (not snake_case-derived) — matches the upstream Entities.java's
         *  all-caps NER label keys (TECH, ORG, LOC, ...). Only TECH is needed here. */
        @JsonProperty("TECH")
        private java.util.List<String> tech;

        public java.util.List<String> getTech() {
            return tech;
        }

        public void setTech(java.util.List<String> tech) {
            this.tech = tech;
        }
    }
}
