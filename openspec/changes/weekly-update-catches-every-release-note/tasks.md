## 1. Paging

- [ ] 1.1 `pipeline/weekly_update/sources.py`: optional `pages` on a source (1 to 10, default 1); fetch `page=2..N` through the same fetcher, merge and de-duplicate by key; any page failure fails the source. Validate the field where sources are loaded. Tests with fixtures.
- [ ] 1.2 `pipeline/sources.yaml`: `pages: 8` on `support-release-notes`.

## 2. Cap

- [ ] 2.1 `scripts/weekly-update/draft-entries.ts`: `MODEL_CALL_CAP = 120`. Update tests that assume 20.

## 3. Checks and backfill

- [ ] 3.1 Run the weekly_update tests, validate tests, unit tests, catalogue validation, no-dashes and `openspec validate --strict`.
- [ ] 3.2 After merge, run the weekly job once and review its pull request.
