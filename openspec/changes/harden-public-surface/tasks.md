## 1. Check the platform

- [ ] 1.1 Confirm from Cloudflare's docs that the Workers Rate Limiting binding works in Pages Functions on the free plan, and how it is configured without a wrangler file. If it does not, stop and ask the owner to choose the design fallback.
- [ ] 1.2 Document the two bindings (`ROUTE_LIMITER`, `TICK_LIMITER`, with limits and periods) in `functions/README.md` and `.env.example`, and the dashboard steps for the owner.

## 2. Bot check guard

- [ ] 2.1 `functions/lib/turnstile.ts`: return `failed` when the secret is unset and `ENVIRONMENT` is `production`; keep `skipped` elsewhere. Unit tests for both.
- [ ] 2.2 `functions/api/health.ts`: add `botCheck: boolean`. Test that no part of the secret is returned.

## 3. Per-visitor limits

- [ ] 3.1 `functions/lib/ratelimit.ts`: key on `cf-connecting-ip` only, IPv6 masked to /64; no address means no AI allowance. Unit tests: rotating /64 addresses share a key, `x-forwarded-for` is ignored, a missing address returns no allowance.
- [ ] 3.2 Replace the KV per-IP check in `/api/route` with `ROUTE_LIMITER`; add `TICK_LIMITER` to `/api/tick` before any KV write. Typed `Env` entries. A missing binding means no AI allowance and dropped ticks, so deploying before the dashboard step is safe. Tests with a fake limiter, including a parallel burst and a missing binding.
- [ ] 3.3 Keep the KV daily budget; wrap every KV call in `/api/route` so failures give the deterministic route and never a model call. Tests with a KV fake that throws on get and on put.
- [ ] 3.4 Update the abuse-control paragraph in `DATA.md` to match (per-visitor counters live in the Rate Limiting binding, not KV).

## 4. Shared links

- [ ] 4.1 Move the link pattern (`NO_LINK`) from `functions/llm/schema.ts` into a shared module imported by both the functions and the app.
- [ ] 4.2 `app/src/features/card/base64Json.ts` and `PromptCardScreen.tsx`: 2,000-character cap on `v`, placeholder-key allowlist, 200-character single-line link-free values. Unit tests for each rule and for a garbled `v`.
- [ ] 4.3 `/start`: submit only on in-app router state, never on `go=1` from a cold URL; the cold URL pre-fills the box. Unit test plus an e2e test that a cold `/start?mode=type&q=hi&go=1` sends no `/api/route` request.
- [ ] 4.4 Build the report-a-wrong-route link from surface and use case ids only. Test that typed text never appears in it.

## 5. Catalogue links

- [ ] 5.1 `pipeline/validate.py`: validate `surface.openUrl`; require `https` for every catalogue URL. Unit tests.
- [ ] 5.2 Add `safeHref` in `app/src/lib/`, route every data-driven `href` and `window.open` through it, and test that `javascript:`, `data:` and `http:` give no link.

## 6. Python lock (main session only: touches CI)

- [ ] 6.1 Generate `pipeline/requirements.lock` with exact `pyyaml` and wheel hashes; keep `requirements.txt` as the human-readable input.
- [ ] 6.2 `ci.yml` and `weekly-update.yml`: `pip install --require-hashes --only-binary :all: -r pipeline/requirements.lock`.
- [ ] 6.3 `.github/dependabot.yml`: `cooldown` of 7 days for the pip ecosystem.

## 7. Wrap up

- [ ] 7.1 Run `pnpm lint && pnpm typecheck && pnpm test:unit && pnpm catalogue:validate && openspec validate --strict`, plus e2e and a11y.
- [ ] 7.2 After deploy, owner adds the two Rate Limiting bindings in the Pages dashboard; check `/api/health` shows `botCheck: true`.
