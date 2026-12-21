# Proposal

## Why

The Claude release notes moved to claude.com/changelog, which posts about 40 short entries a week, 20 per page. The weekly job reads only the first page and drafts at most 20 items, so most new features never reach the Radar. The source was also broken from 25 November to 16 December, and about 95 entries from that gap (for example Home Screen widgets on iPhone) were never picked up. A guide that misses the latest real features is not useful.

## What Changes

- A source in `pipeline/sources.yaml` can set `pages` (1 to 10). The job then also reads `?page=2` up to that page, so a week with more than one page of entries is read in full. The Claude release notes source reads 8 pages (about four weeks), which also covers a missed week.
- The model call cap per run goes from 20 to 120. A normal week needs about 40.
- One-off backfill: run the weekly job once after merge so the gap entries are drafted.

## Capabilities

### New Capabilities
- None.

### Modified Capabilities
- `weekly-catalogue-update`: "Fixed list of official sources" gains optional paging; "Capped AI drafting" raises the cap to 120.

## Impact

- `pipeline/sources.yaml`, `pipeline/weekly_update/sources.py` (paging), `pipeline/validate.py` if it checks source fields, tests.
- `scripts/weekly-update/draft-entries.ts`: `MODEL_CALL_CAP = 120`, tests.
- No workflow change. Cost: up to 120 small Workers AI calls a week instead of 20, a few cents at most.
