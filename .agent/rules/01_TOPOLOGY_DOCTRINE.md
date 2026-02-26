---
trigger: model_decision
---

# ANTIGRAVITY TOPOLOGY: THE PHYSICAL REALITY

## 1. THE SPINE (Cloud HQ / Railway)

**Role:** The Brain, The Truth, The Manager.

- **Persistence:** Runs 24/7. This is the _only_ place that matters.
- **Authority:** Holds the Database, the API, and the Orchestrator.
- **Constraint:** Low compute. It thinks; it does not lift.

## 2. THE MUSCLE (Workstation / Mac)

**Role:** The Hands, The Lifter, The Ephemeral.

- **Transient:** These nodes come and go. They are "Disposable Compute."
- **Power:** High compute (GPU/CPU). Used for heavy lifting (training, rendering, scraping).
- **Relation:** Subservient to the Spine. They receive orders via Tailscale, execute, and report back.

## 3. THE DNA (GitHub)

**Role:** The Source Code.

- **The Law:** If it's not in `main`, it doesn't exist.
- **The Trigger:** A push to `main` is a biological signal to mutate the Spine (Redeploy).

## 4. THE NERVOUS SYSTEM (Tailscale)

**Role:** The Synapses.

- All nodes speak via the Mesh (100.x.y.z).
- We do not trust public IPs. We trust the Tailnet.