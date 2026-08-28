package com.techpulse.trenddetector.topology;

/**
 * Rolling EWMA baseline for one (technology, sourceType) key, persisted in the
 * {@value SpikeDetectionProcessor#STORE_NAME} state store (changelog-backed for fault tolerance —
 * on restart, Kafka Streams restores this from the changelog topic before resuming).
 */
public class EwmaState {

    private String technology;
    private String sourceType;
    private double emaMean;
    private double emaVar;
    private int windowsSeen;

    public EwmaState() {
    }

    public EwmaState(String technology, String sourceType, double emaMean, double emaVar, int windowsSeen) {
        this.technology = technology;
        this.sourceType = sourceType;
        this.emaMean = emaMean;
        this.emaVar = emaVar;
        this.windowsSeen = windowsSeen;
    }

    public String getTechnology() {
        return technology;
    }

    public void setTechnology(String technology) {
        this.technology = technology;
    }

    public String getSourceType() {
        return sourceType;
    }

    public void setSourceType(String sourceType) {
        this.sourceType = sourceType;
    }

    public double getEmaMean() {
        return emaMean;
    }

    public void setEmaMean(double emaMean) {
        this.emaMean = emaMean;
    }

    public double getEmaVar() {
        return emaVar;
    }

    public void setEmaVar(double emaVar) {
        this.emaVar = emaVar;
    }

    public int getWindowsSeen() {
        return windowsSeen;
    }

    public void setWindowsSeen(int windowsSeen) {
        this.windowsSeen = windowsSeen;
    }
}
