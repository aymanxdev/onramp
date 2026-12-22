## 1. Policy and copy

- [x] 1.1 `app/public/_headers`: add `https://static.cloudflareinsights.com` to `script-src` and `https://cloudflareinsights.com` to `connect-src`; nothing else.
- [x] 1.2 `DATA.md` and `app/src/content/privacy.ts` (word for word), `app/src/content/how.ts`, and the privacy lines in `docs/DEVELOPER_BRIEF.md` and `docs/DESIGNER_BRIEF.md`.

## 2. Checks

- [ ] 2.1 lint, typecheck, unit, build, e2e, a11y, no-dashes, `openspec validate --strict`.
- [ ] 2.2 After deploy, confirm the beacon loads on the live site with no CSP errors.
