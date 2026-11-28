# Design

## Context

- Pages Functions on the free plan, with KV `ONRAMP_KV` and the Workers AI binding. Bindings and secrets live in the Pages dashboard, and there is no wrangler config in the repo.
- Today, per-IP limits and the daily AI budget are KV get-then-put (`functions/lib/ratelimit.ts`). That is not atomic, and KV is eventually consistent. The IP comes from `cf-connecting-ip`, then `x-forwarded-for`, then `unknown`.
- `functions/lib/turnstile.ts` returns `skipped` when the secret is unset, and `route.ts` only rejects `failed`.
- Card values come from `?v=` via `app/src/features/card/base64Json.ts`, with no key or size checks.
- Type it navigates to `/start?mode=type&q=<text>&go=1`. Whatever is at that URL, including a cold open, is submitted to `/api/route`.
- `WRONG_ROUTE_ISSUE_URL` is prefilled with the current route URL, which for Type it encodes the typed text.
- `pipeline/validate.py` checks `officialUrl` and step `href` (http or https, allowed hosts) but not `surface.openUrl`.
- `pipeline/requirements.txt` is `pyyaml>=6.0.3`, installed with plain `pip install -r`.
- Lifetime production use is 6 routes and 1 model call, so there is no data to migrate and no traffic to protect during rollout.

## Goals / Non-Goals

**Goals:**
- Scripts cannot spend the AI budget or the KV quota faster than one honest visitor could.
- A shared link cannot put someone else's words on an Onramp card, spend the budget, or move typed text to GitHub.
- Every installed Python package is the exact reviewed build.

**Non-Goals:**
- Accounts, cookies or any per-visitor storage beyond what `DATA.md` already allows.
- Moving the metrics counters off KV (Analytics Engine or D1). Worth doing if traffic grows, but not now.
- Changing the AI budget numbers or the model.

## Decisions

1. **Bot check guard.** `verifyTurnstile` returns `failed` when the secret is unset and `env.ENVIRONMENT === 'production'`. `/api/health` adds `botCheck: boolean`.
   - Rejected: failing at startup. Pages Functions have no startup hook, and a hard error would also take down the deterministic path.
2. **Per-visitor key.** Only `cf-connecting-ip` is used. IPv6 is masked to its first four hextets (/64), and IPv4 is used whole. The key is still salted and hashed, as today. With no address, the request skips the AI path.
3. **Atomic per-visitor limits.** Use the Workers Rate Limiting binding (`env.ROUTE_LIMITER.limit({ key })` and `env.TICK_LIMITER.limit({ key })`), which keeps its counters in Cloudflare and not in KV. The first task checks that the binding is available to Pages Functions on this plan. If it is not, the fallback is a WAF rate limiting rule on `/api/route` and `/api/tick` (this needs the site on a Cloudflare zone; the free plan allows one rule), with the code keeping its KV limit as a second layer. The owner decides before implementation continues, if the fallback is needed.
   - Rejected: a Durable Object counter. Pages cannot define one, so it would need a separate Worker deployment for a hobby-scale problem.
4. **Daily budget stays in KV.** It is a global, coarse backstop. Overshoot from races is bounded once per-visitor limits are atomic.
5. **KV failure handling.** Each KV call in `route.ts` is wrapped:
   - a read error counts as a cache miss;
   - a budget or limit read or write error counts as "no allowance", so no model is called;
   - counter and cache writes stay in `waitUntil`, and their errors are swallowed.
   The response is always the deterministic route at worst.
6. **Card values.** `decodeValues` takes the route's placeholder keys. It rejects a raw `v` over 2,000 characters, drops unknown keys, and drops values that are over 200 characters, contain a newline, or match the same link pattern the draft schema uses (`NO_LINK` in `functions/llm/schema.ts`, moved to a shared module both sides import).
7. **No auto-submit from a cold URL.** The in-app submit passes router state (`state: { submit: true }`), which is not part of the URL. `/start` submits only when that state is present. `go=1` in a URL just pre-fills the box. Guide me is deterministic and keeps its current flow.
8. **Report link.** It is built from the route's surface id and use case id only (`?template=wrong-route.yml&surface=…&usecase=…`), never from `location.href`.
9. **Links.**
   - `validate.py` gains `openUrl` and tightens the check to `https` only.
   - A small `safeHref(url)` in `app/src/lib/` returns the URL only if it parses with protocol `https:`. Every data-driven `href` and `window.open` goes through it.
10. **Python lock.**
    - `pipeline/requirements.lock` holds `pyyaml==<version>` with `--hash` lines for the published wheels. It is generated once with `pip download --only-binary :all:` plus `pip hash`, so no new tool is added.
    - CI and the weekly job run `pip install --require-hashes --only-binary :all: -r pipeline/requirements.lock`.
    - `.github/dependabot.yml` gets `cooldown: { default-days: 7 }` for the pip ecosystem, which gives the 7-day release-age wait for Python pins.
    - The CI and workflow edits are made by the main session, not a subagent, per `CLAUDE.md`.

## Risks / Trade-offs

- **Rate Limiting binding on Pages is unverified.** Task 1 checks it before any limiter code is written. The fallback (decision 3) changes the owner's dashboard work but not the spec.
- **/64 bucketing** can group visitors behind one IPv6 network, such as a household or an office. That is acceptable at a 1 per day AI limit, since they still get deterministic routes.
- **Rate Limiting binding counters are per Cloudflare location** and approximate across locations. That is still far tighter than KV races, and the daily budget remains the global cap.
- **Dropping auto-submit** adds one tap for anyone sharing a Type it link. That is intended.
- **Pinned PyYAML** needs Dependabot PRs to update it. With the cooldown they arrive at most weekly.
