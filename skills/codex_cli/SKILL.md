---
name: codex_cli
description: Interface for Codex CLI agent.
---

# Codex CLI Skill

This skill allows you to interact with the Codex agent via CLI.

## Usage

Use the `run_command` tool to execute `codex` commands.

### Common Commands

- `codex exec <prompt>`: Run Codex non-interactively.
- `codex review`: Run a code review.
- `codex apply`: Apply latest diff produced by Codex.
- `codex sandbox`: Run commands within a Codex sandbox.

### Location
Binary located at: `/home/devon/.npm-global/bin/codex`
