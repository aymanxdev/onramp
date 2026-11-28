# Proposal

## Why

The security review on 2026-11-28 found that the public API can be scripted into using up the day's AI budget or the free KV quota, that a crafted link can show an attacker's text on a genuine Onramp prompt card, and that the weekly job installs an unpinned PyYAML while holding write tokens. None is exploited today (lifetime use is a handful of requests), but all of them should be closed before Onramp is promoted publicly. The worst finding, typed text in the route cache, was already fixed in #43.

## What Changes

- The bot check fails closed in production when its secret is missing, and `/api/health` says whether it is configured. (The secret is set today; this stops a silent switch-off later.)
- Per-visitor limits key on the visitor's network rather than the exact address: IPv6 by /64, and no `x-forwarded-for` or shared `unknown` bucket.
- Per-visitor limits on `/api/route` and `/api/tick` move from KV read-then-write to Cloudflare's Rate Limiting binding, which is atomic. The global daily AI budget stays in KV as a backstop.
- When KV fails, `/api/route` still answers with the deterministic route instead of a 500, and the AI path stays closed.
- Prompt card links (`/card/$id?v=`) accept only the route's own placeholder keys, with a size cap on the whole value and on each field; anything else is dropped.
- Opening a link cold never sends text to the model by itself. Only a submit inside the app does.
- The "report a wrong route" link does not carry the visitor's typed text to GitHub.
- Catalogue `surface.openUrl` is validated like `officialUrl`, and every catalogue link must be `https`. The app refuses to render any other scheme.
- CI and the weekly job install Python dependencies from a hash-pinned lock file.

## Capabilities

### New Capabilities
- `api-abuse-controls`: how the public API protects the AI budget and KV quota: bot check, per-visitor limits, the daily budget and behaviour when KV fails.
- `shared-links`: what a link someone shares can and cannot make Onramp show or do: prompt card values, route links, cold opens and the report link.
- `catalogue-links`: which catalogue URLs are allowed and how the app renders them.
- `dependency-pinning`: how CI and the weekly job install third-party Python packages.

### Modified Capabilities
- None.

## Impact

- `functions/api/route.ts`, `functions/api/tick.ts`, `functions/api/health.ts`, `functions/lib/turnstile.ts`, `functions/lib/ratelimit.ts`, `functions/lib/metrics.ts`, `functions/lib/env.ts`, `functions/README.md`.
- Cloudflare Pages dashboard: two Rate Limiting bindings (owner sets them up; names in `functions/README.md` and `.env.example`).
- `app/src/features/card/`, `app/src/features/intake/`, `app/src/features/route/RouteScreen.tsx`, `app/src/content/footer.ts`, a shared `safeHref` helper used by catalogue links.
- `pipeline/validate.py`, `pipeline/requirements.txt` and a new `pipeline/requirements.lock`.
- `.github/workflows/ci.yml` and `.github/workflows/weekly-update.yml` (owner-approved CI change; not done by subagents).
- No new data is stored: the counters in `DATA.md` stay as they are. Its abuse-control paragraph is updated, because per-visitor counters move out of KV into the Rate Limiting binding.
