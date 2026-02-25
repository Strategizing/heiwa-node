---
name: opencode_cli
description: Interface for OpenCode CLI agent.
---

# OpenCode CLI Skill

This skill allows you to interact with the OpenCode agent via CLI.

## Usage

Use the `run_command` tool to execute `opencode` commands.

### Common Commands

- `opencode <prompt>`: Start a session with a prompt.
- `opencode -c`: Continue the last session.
- `opencode models`: List available models.
- `opencode pr <number>`: Fetch and checkout a PR, then run opencode.

### Location
Binary located at: `/home/devon/.opencode/bin/opencode`
