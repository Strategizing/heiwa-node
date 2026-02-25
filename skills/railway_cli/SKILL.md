---
name: railway_cli
description: Interface for interactng with Railway via the CLI.
---

# Railway CLI Skill

This skill allows you to interact with Railway CLI.

## Usage

Use the `run_command` tool to execute `railway` commands.

### Common Commands

- `railway status`: Show information about the current project.
- `railway run <command>`: Run a local command using variables from the active environment.
- `railway logs`: View build or deploy logs.
- `railway up`: Upload and deploy project.
- `railway down`: Remove/rollback.
- `railway variables`: Manage environment variables.

### Prerequisite
Ensure `/usr/local/bin/railway` is in your PATH.
