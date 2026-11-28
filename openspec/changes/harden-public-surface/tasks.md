## 1. Check the platform

- [x] 1.1 Confirm whether the Workers Rate Limiting binding works in Pages Functions. It does not (it is not in the Pages bindings list), and a WAF rule needs a custom domain. The owner chose to keep KV limits for now (design decision 3).

## 2. Bot check guard

- [x] 2.1 `functions/lib/turnstile.ts`: return `failed` when the secret is unset and `ENVIRONMENT` is `production`; keep `skipped` elsewhere. Unit tests for both.
- [x] 2.2 `functions/api/health.ts`: add `botCheck: boolean`. Test that no part of the secret is returned.

## 3. Per-visitor limits

- [x] 3.1 `functions/lib/ratelimit.ts`: key on `cf-connecting-ip` only, IPv6 masked to /64; no address means no AI allowance. Unit tests: rotating /64 addresses share a key, `x-forwarded-for` is ignored, a missing address returns no allowance.
- [x] 3.2 Keep the KV per-visitor and daily budget checks; wrap every KV call in `/api/route` so failures give the deterministic route and never a model call. Tests with a KV fake that throws on get and on put.
- [x] 3.3 `/api/stats`: a KV read failure returns zeros with a success status. Test with a throwing KV fake.
- [x] 3.4 Test that a replayed bot check token is rejected (siteverify fake returning `timeout-or-duplicate`).

## 4. Shared links

- [x] 4.1 Move the link pattern (`NO_LINK`) from `functions/llm/schema.ts` into a shared module imported by both the functions and the app.
- [x] 4.2 `app/src/features/card/base64Json.ts` and `PromptCardScreen.tsx`: 2,000-character cap on `v`, placeholder-key allowlist, 200-character single-line link-free values. Unit tests for each rule and for a garbled `v`.
- [x] 4.3 `/start`: submit only on in-app router state, never on `go=1` from a cold URL; the cold URL pre-fills the box. Unit test plus an e2e test that a cold `/start?mode=type&q=hi&go=1` sends no `/api/route` request.
- [x] 4.4 Build the report-a-wrong-route link from surface and use case ids only. Test that typed text never appears in it.

## 5. Catalogue links

- [x] 5.1 `pipeline/validate.py`: validate `surface.openUrl`; require `https` for every catalogue URL. Unit tests.
- [x] 5.2 Add `safeHref` in `app/src/lib/`, route every data-driven `href` and `window.open` through it, and test that `javascript:`, `data:` and `http:` give no link.

## 6. Python lock (main session only: touches CI)

- [x] 6.1 Generate `pipeline/requirements-lock.txt` (named so Dependabot keeps its hashes updated) with exact `pyyaml` and wheel hashes; keep `requirements.txt` as the human-readable input.
- [x] 6.2 `ci.yml` and `weekly-update.yml`: `pip install --require-hashes --only-binary :all: -r pipeline/requirements-lock.txt`.
- [x] 6.3 `.github/dependabot.yml`: `cooldown` of 7 days for the pip ecosystem.

## 7. Wrap up

- [x] 7.1 Run `pnpm lint && pnpm typecheck && pnpm test:unit && pnpm catalogue:validate && openspec validate --strict`, plus e2e and a11y.
- [ ] 7.2 After deploy, check `/api/health` shows `botCheck: true`.
