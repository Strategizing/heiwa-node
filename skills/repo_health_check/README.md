# Repo Health Check Skill

This skill wraps the platform's `verify_repo_safety.py` logic to provide a standardized, auditable way to check repository health.

## Interface

### Inputs

None. Runs against the current repository state.

### Outputs

- `status`: "PASS" or "FAIL"
- `violations_count`: Integer count of violations.
- `violations_list`: List of strings describing each violation.

## Execution

Delegates to `cli/scripts/verify_repo_safety.py`. Uses regex pattern matching defined in the platform boundaries.
