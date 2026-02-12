# Anomaly Detection Service

## Purpose
I analyze incoming telemetry and flag abnormal patterns. I started with rule-based detection and kept the service model-agnostic so I can drop in statistical or ML models later.

## Inputs
- Normalized events

## Outputs
- Anomaly events with confidence and features
