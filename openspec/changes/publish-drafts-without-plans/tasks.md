## 1. Drafting

- [x] 1.1 `scripts/weekly-update/draft-entries.ts`: drafts get `plans: []`, no confirm-plans comment; model drafts with a surface publish, stubs stay drafts. Update tests.

## 2. App

- [x] 2.1 One helper for "plans or fallback link", used by every place that renders feature plans; fallback text "Check plans on the official page" linking via `safeHref`. Unit tests, and a11y still passes.

## 3. Clean-up

- [x] 3.1 Remove `public-benefit-investment` and `independent-evaluators` from `pipeline/catalogue.yaml`.
- [x] 3.2 Clear plans on `monthly-recap`, `install-artifacts-as-apps` and `file-transfers-with-connected-apps` and publish them.
- [x] 3.3 Skipped by owner decision: the AI token was removed, so the 8 old wording-less stubs (October and November items) stay hidden drafts.
- [x] 3.4 Run `pnpm --dir app data:build`, catalogue validation, no-dashes, unit, e2e and a11y.
