---
name: github_cli
description: Interface for interacting with GitHub via the CLI (gh).
---

# GitHub CLI Skill

This skill allows you to interact with GitHub CLI (`gh`).

## Usage

Use the `run_command` tool to execute `gh` commands.

### Common Commands

- `gh pr checkout <number>`: Checkout a Pull Request.
- `gh pr create`: Create a Pull Request.
- `gh mr list`: List merge requests (if configured).
- `gh issue list`: List issues.
- `gh repo view`: View repository information.

### Prerequisite
Ensure `gh` is installed and in your PATH.
**Note:** `gh` appears to be missing from standard paths in this environment. Install it if necessary.
