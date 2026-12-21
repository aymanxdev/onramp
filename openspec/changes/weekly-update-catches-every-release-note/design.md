# Design

## Paging

`pages` is optional and defaults to 1. For page N above 1 the job fetches the source URL with `page=N` added to its query string, on the same host and through the same fetch function and limits. Items from all pages are merged and de-duplicated by key before the snapshot comparison, so overlapping pages are harmless. A page that fails to fetch or parse fails the whole source, the same as today, so a partial read never marks items as seen. Reading a fixed number of pages keeps the job simple and deterministic; 8 pages of 20 is about four weeks of entries.

## Cap

120 calls covers a normal week (about 40) and the one-off backfill (about 115) in one run. Calls stay sequential; at a few seconds each the run stays inside the workflow's 20 minute timeout. Items beyond the cap still get hidden stubs.

## Alternatives

- Stop paging when a page holds only known keys: saves a few requests, but needs the snapshot inside the fetch step. Not worth it at 8 requests a week.
- A manual dispatch input for the cap: needs a workflow change, which this repo's tooling cannot push without extra scope. A fixed higher cap is simpler.
