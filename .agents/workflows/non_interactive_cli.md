---
description: How to use non-interactive CLI tools effectively (Railway, GitHub, Cloudflare, Tailscale, PicoClaw, OpenClaw)
---

# Non-Interactive CLI Guide for Agents

When operating as an AI agent, you cannot interact with TTY prompts or interactive sessions. You must use CLI tools in non-interactive (headless) modes. This guide outlines how to use common CLIs safely and effectively without hanging the process.

## 1. Railway (`railway`)
Railway CLI can hang if it asks for login or confirmation. 

### Authentication
Always use a project token rather than `railway login`.
Set the environment variable: `export RAILWAY_TOKEN="your-project-token"`

### Deploying
- **CI Mode**: `railway up --ci` streams the build log and exits when the build completes. This is ideal when you need to confirm success.
- **Detach Mode**: `railway up -d` or `railway up --detach` uploads files and returns immediately.
- **Targeting**: Specify `--service <name>` and `--environment <name>` to avoid interactive prompts if multiple exist.

## 2. GitHub (`gh`)
The `gh` CLI frequently prompts for interactive input (e.g., selecting a repo or text editor).

### Authentication
Set `GH_TOKEN` to a Personal Access Token (PAT). `gh` automatically uses this and avoids login prompts.

### Avoiding Prompts
- Set `GH_PROMPT_DISABLED=1` in your environment to strictly disable all interactive prompts (it will error out if it needs input instead of hanging).
- Use flags like `--yes`, `--fill`, or provide all necessary arguments (e.g., `gh pr create --title "Fix" --body "Details"`).

## 3. Cloudflare (`wrangler`)
Wrangler will prompt for login and confirmations.

### Authentication
Instead of `wrangler login`, use API tokens:
```bash
export CLOUDFLARE_ACCOUNT_ID="your_account_id"
export CLOUDFLARE_API_TOKEN="your_api_token"
```

### Automation Flags
- **`--yes`**: Automatically accept all confirmation prompts (e.g., `wrangler deploy --yes`).
- **`--env <name>`**: Target the specific environment to avoid ambiguity.
- **`--config`**: Explicitly point to the `wrangler.toml` file.

## 4. Tailscale (`tailscale`)
Tailscale normally opens a browser window for authentication on `tailscale up`.

### Headless Authentication
Use an auth key generated from the Tailscale admin console:
```bash
sudo tailscale up --authkey=tskey-auth-XXXXXXX
```
*(Note: on macOS, running `tailscale` without `sudo` may interact with the GUI app. In a daemon/agent context, ensure you are interacting with the CLI daemon correctly.)*

## 5. PicoClaw (Local Wrapper)
The codebase contains a `picoclaw_exec.py` wrapper specifically designed to handle `picoclaw` execution safely.

### Usage
It accepts input either as command-line arguments or via `stdin`.
```bash
# As arguments:
python cli/scripts/agents/wrappers/picoclaw_exec.py search "heiwa architecture"

# As JSON payload via stdin:
echo '{"command": "search", "args": ["heiwa architecture"]}' | python cli/scripts/agents/wrappers/picoclaw_exec.py
```
**Options to override:**
- `PICOCLAW_BIN`: Path to the picoclaw binary.
- `PICOCLAW_TIMEOUT`: Timeout in seconds (default 180).

## 6. OpenClaw (Local Wrapper)
The codebase includes `openclaw_exec.sh` to safely execute OpenClaw agents.

### Modes
It supports `gateway` (via API), `local` (embedded), or `auto` modes. It expects the payload either as the first argument or via `stdin`.

### Usage
```bash
# Using auto mode (default):
echo "Task description" | ./cli/scripts/agents/wrappers/openclaw_exec.sh

# Using explicit arguments and local mode:
export OPENCLAW_EXEC_MODE=local
export OPENCLAW_AGENT_ID=main
./cli/scripts/agents/wrappers/openclaw_exec.sh "Execute this task"
```
**Key environment variables:**
- `OPENCLAW_EXEC_MODE`: `auto`, `gateway`, `local`
- `OPENCLAW_AGENT_ID`: Default `main`
- `OPENCLAW_THINKING`: Default `high`
- `OPENCLAW_TIMEOUT`: Default `600`
