# Signals Local

A persistence primitive that acts as a "Nervous System" record for local runs.

## Behavior

Appends a JSON object to `runtime/signals/signals.jsonl`.
Also optionally writes individual run signal to `runtime/signals/<RUN_ID>.json`.

## Inputs

- `run_id`: The ID of the chain run.
- `status`: Final status.
- `summary`: Short summary.
