# Skill: Repo Health Check

**Purpose**: Validate repository state against security and architecture boundaries.

**When to use**:

- Before committing code.
- When verifying the safety of a plan.
- As a pre-condition for sensitive operations.

**Behavior**:

- Scans all files (respecting gitignore) for:
  - Absolute paths (hardcoded)
  - Secrets / Keys
  - Forbidden file extensions
  - Product code in Platform directories
- Returns a list of violations.
- Fails if violations > 0.

**Constraint**:

- This skill is READ-ONLY. It does not fix violations.
