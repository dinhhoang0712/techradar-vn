package com.techpulse.trenddetector.model;

import java.time.OffsetDateTime;
import java.util.List;

/**
 * Minimal mirror of apps/backend's wire shape for {@code extracted_jobs} — only crawled_at (event
 * time) and data.technologies (already pre-flattened by the upstream extraction pipeline, unlike
 * articles which only carry data.entities.TECH). See
 * apps/backend/.../features/kafka/event/ExtractedJob.java + ExtractedJobData.java.
 */
public class ExtractedJobEvent {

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
        private List<String> technologies;

        public List<String> getTechnologies() {
            return technologies;
        }

        public void setTechnologies(List<String> technologies) {
            this.technologies = technologies;
        }
    }
}
