# Exec Patch

The first Production Execution Skill.

## Capabilities

- Apply file content replacements (regex/string match).
- Apply unified diffs (future).
- Run verification checks.

## Safety

- Enforces Allowlist.
- Enforces Clean Git State.
- Reverts on error.

## Usage

Called by `chain_runner` when `execution.enabled: true`.

## Inputs

- `edits`: List of edit objects:
  ```json
  {
    "file": "path/to/file",
    "type": "replace",
    "pattern": "regex",
    "replacement": "string"
  }
  ```
