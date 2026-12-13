# Plan — fix-kpt-vscode-reconnect

## Objective
Eliminate KPT VSCode reconnect loops without restarting or changing Malik/Biezz sessions.

## Known evidence
- KPT and Malik Unix sockets exist and return HTTP 200 directly.
- KPT log records `Unknown reconnection token (never seen)` during startup, then stable reconnects.
- IDE gateway proxies WebSocket upgrades directly to per-user sockets.
- Hermes API route returns 401 when a client sends an invalid/missing gateway key; this is a separate auth path.

## Scope
- Inspect and minimally harden the IDE gateway/WebSocket routing and KPT runtime state.
- Add a reproducible health/regression check.
- Restart only KPT if required after code change.

## Non-scope
- No changes to Malik or Biezz processes.
- No password/token rotation.
- No dependency upgrades or `hermes doctor --fix`.

## Phases
1. Root-cause confirmation: inspect gateway, users, sockets, logs, and current process state.
2. Minimal code fix only if a gateway defect is proven; otherwise reset stale KPT runtime safely.
3. Independent validation: test KPT/Malik/Biezz isolation, HTTP and WebSocket paths, and inspect logs.

## Risks and mitigations
- Gateway restart could affect all users: avoid unless necessary; prefer isolated KPT restart.
- Auth changes could expose sessions: do not alter auth logic without a failing reproduction.
- Stale session cleanup could drop KPT only: verify target PID/socket before action.

## Acceptance criteria
- KPT endpoint remains reachable and no new reconnect-token errors appear after a fresh client connection.
- Malik and Biezz sockets/processes remain unchanged and healthy.
- Any code change has a runnable regression check and independent review.
