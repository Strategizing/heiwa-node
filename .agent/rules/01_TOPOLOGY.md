---
trigger: model_decision
---

# ANTIGRAVITY TOPOLOGY

## 1. THE MONOREPO STRUCTURE

- `/fleets`: The physical deployment targets.
  - `/core`: The Spine (Railway). Runs 24/7.
  - `/field-op`: The Muscle (Local). Runs on demand.
- `/libs`: The Brain. Shared logic (SDK, DB, Networking) used by all fleets.
- `/incubation`: The Lab. Non-production experiments.

## 2. THE NETWORK (TAILSCALE)

We operate on a Zero-Trust Mesh.

- **Cloud HQ:** `100.x.y.z` (Tags: `tag:spine`)
- **Workstation:** `100.a.b.c` (Tags: `tag:muscle`)
- All inter-node communication happens over the Mesh, never the public internet.