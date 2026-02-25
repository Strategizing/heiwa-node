# Skill: Chain Runner

**Purpose**: Execute the "Standard Chain" (Health -> Planning) locally.

**Behavior**:

1.  Read Proposal from `runtime/proposals`.
2.  Run `repo_health_check`.
    - If FAIL: STOP.
    - If PASS: Proceed.
3.  Run `planning`.
4.  Emit `SkillResult` for each step.
5.  Emit `CHAIN_RESULT.json`.

**Safety**:

- Do NOT run arbitrary scripts.
- Do NOT bypass `repo_health_check`.
- Do NOT access network.
