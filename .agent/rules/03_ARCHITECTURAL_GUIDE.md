---
trigger: model_decision
---

# ANTIGRAVITY ARCHITECTURAL GUIDE

## 1. DIRECTORY STRUCTURE

```
heiwa-limited/
├── fleets/                 # Deployment targets (Physical locations)
│   ├── core/               # The Railway Spine (24/7)
│   │   ├── Dockerfile      # Container definition
│   │   ├── start.sh        # Ignition script (Tailscale + Agent)
│   │   ├── agent.yaml      # OpenClaw agent config
│   │   └── requirements.txt
│   └── field-op/           # The Local Muscle (Workstation)
├── libs/                   # Shared logic (The "Heiwa SDK")
│   └── heiwa_sdk/          # Database, Config, Notifiers
├── incubation/             # Experiments (Not deployed)
└── railway.toml            # Infrastructure-as-Code
```

## 2. THE BUILD PROCESS (Config-as-Code)

1. **Git Push** to `main`.
2. Railway detects change via `railway.toml`.
3. Builder uses `root = "/"` (Repo Root Context).
4. Dockerfile executes:
   - `COPY libs/ /app/libs/` (The Brain)
   - `COPY fleets/hub/ /app/fleets/hub/` (The Spine)
   - Static Tailscale binary install to `/usr/local/bin`
5. `start.sh` runs at container boot:
   - Starts `tailscaled` (userspace mode)
   - Authenticates with `RAILWAY_TAILSCALE_AUTH_KEY`
   - Launches the OpenClaw agent

## 3. CRITICAL: RAILWAY CONFIG-AS-CODE

**Railway MUST be bound to `railway.toml`.**

Go to: Railway → Service → Settings → Config-as-Code → Add File Path → `railway.toml`

If this is not set, Railway ignores the file and uses ClickOps settings.