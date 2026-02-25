# Node Shield Check

Verifies the physical integrity of the Node environment before execution.

## Checks

1.  **Network**: No listening ports on 0.0.0.0 (Global) or wildcard.
    - Uses `ss -tulpn` or `netstat`.
    - Fail if any non-loopback listener is found (unless explicitly allowed, which is currently NONE).
2.  **Runtime**: Verifies `runtime/inbox`, `runtime/runs`, `runtime/state` exist.

## Usage

Run as the first step in the Chain.
