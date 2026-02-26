---
trigger: model_decision
---

# OPERATIONAL DOCTRINE

## 1. THE BUILD CYCLE

1. **Edit:** Agent modifies code in `/fleets` or `/libs`.
2. **Commit:** `git push origin main`.
3. **Build:** Railway detects change via `railway.toml`.
4. **Deploy:** Dockerfile builds from Root Context (`/`).
5. **Verify:** Agent checks `[ANTIGRAVITY]` logs for heartbeat.

## 2. THE TRUTH PROTOCOL

- Never assume a service is online. Verify with `ping` or `curl`.
- Never assume a dependency exists. Verify with `which`.
- If a build fails, do not guess. Read the logs.