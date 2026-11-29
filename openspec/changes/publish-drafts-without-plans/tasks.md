## 1. Drafting

- [ ] 1.1 `scripts/weekly-update/draft-entries.ts`: drafts get `plans: []`, no confirm-plans comment; model drafts with a surface publish, stubs stay drafts. Update tests.

## 2. App

- [ ] 2.1 One helper for "plans or fallback link", used by every place that renders feature plans; fallback text "Check plans on the official page" linking via `safeHref`. Unit tests, and a11y still passes.

## 3. Clean-up

- [ ] 3.1 Remove `public-benefit-investment` and `independent-evaluators` from `pipeline/catalogue.yaml`.
- [ ] 3.2 Clear plans on `monthly-recap`, `install-artifacts-as-apps` and `file-transfers-with-connected-apps` and publish them.
- [ ] 3.3 Redraft the 8 wording-less stubs once with the model, with plans empty, then publish those that get a surface.
- [ ] 3.4 Run `pnpm --dir app data:build`, catalogue validation, no-dashes, unit, e2e and a11y.
