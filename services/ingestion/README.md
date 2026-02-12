# Ingestion Service

## Purpose
I normalize logs, metrics, and traces into a common event envelope and push them into the event stream.

## Inputs
- Raw logs
- Raw metrics
- Raw traces

## Outputs
- Normalized events

## Notes
I keep this service lightweight so I can swap Kafka, Kinesis, or a local simulator without rewriting the pipeline.
