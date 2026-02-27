# Heiwa Node (Portable Secure Access Layer)

`heiwa-node` is the portable Heiwa repo for non-Devon devices.

## Role (Phase 1 target)

- Secure local capability exposure to Heiwa Cloud HQ
- Local execution wrappers for installed tools/resources under policy gates
- Cross-platform support target: macOS, Windows/WSL, Linux

## Non-Goals

- It is not the primary control/development surface for Devon's MacBook
- It should not duplicate Cloud HQ orchestration logic from `heiwa-limited`

## Relationship to Cloud HQ

- Cloud HQ repo/runtime: `/Users/dmcgregsauce/heiwa-limited`
- Node repo: `/Users/dmcgregsauce/heiwa-node`
- Cloud HQ integration contract: `config/heiwa/heiwa_node_repo_contract_v1.json`

## Status

Current folder is a prototype/scaffold. The repo is being refactored toward a contract-first portable node with a minimal trusted core.

## V1 Canonical Runtime Note

For Heiwa Enterprise-Functional V1, the canonical production execution path is in:
- `/Users/dmcgregsauce/heiwa-runtime/cli/scripts/agents/worker_manager.py`

This repo remains:
- portable-node scaffolding
- compatibility/prototyping surface
- future packaging target for non-primary devices

It is not the canonical V1 control-plane or privileged executor implementation.
