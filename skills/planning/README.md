# Planning Skill

The Planning Skill is a "Level 2" cognitive skill. It does not touch the filesystem directly but transforms "Intent" into "Plan".

## Interface

### Inputs

- `proposal`: The natural language request or architectural proposal.
- `context`: (Optional) Current system state or file listings.

### Outputs

- `plan_content`: The structured plan text.
- `status`: "SUCCESS" or "NEEDS_CLARIFICATION".

## Usage

Used by the Node to refine work before delegation to execution skills.
