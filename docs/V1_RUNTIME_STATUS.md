# Heiwa Agents Repo: V1 Runtime Status

## Purpose in V1

This repo is a portable-node and agent packaging scaffold for future cross-device distribution.

## What is Canonical in V1 (Elsewhere)

- Control plane runtime: `/Users/dmcgregsauce/heiwa-runtime/fleets/hub/*`
- Canonical Mac executor: `/Users/dmcgregsauce/heiwa-runtime/cli/scripts/agents/worker_manager.py`
- Operator layer / daemon workflows: `/Users/dmcgregsauce/heiwa-core`

## What this Repo Should Avoid in V1

- Becoming the primary runtime executor for Heiwa V1
- Duplicating canonical subject schemas/contracts already owned by `heiwa-runtime`
- Hardcoding local operator-state paths (`/Users/dmcgregsauce/.codex/heiwa`)

## V1 Alignment Goal

Keep manifests/contracts and portable-node structure aligned with `heiwa-runtime` so a post-V1 migration to a portable packaged worker is straightforward.
