# Proposal

## Why

New features found by the weekly job stay hidden until the owner confirms their plans and availability, and in practice that check never happens, so the Radar never shows them. The model-guessed plans are also the one risky fact in a draft. If plans are left out and visitors are sent to the official page for them, drafts can go live without anyone checking them and without Onramp stating anything it has not verified.

## What Changes

- A model-drafted feature is published with no plans, instead of plans defaulted from the guessed surface. Plans are added only when the owner sets them by hand.
- Wherever a feature's plans would be shown, a feature with no plans shows "Check plans on the official page" with its official link.
- Stub entries (no model wording) still stay as drafts.
- One-off clean-up: remove the two company-news drafts. Clear the guessed plans from the three model drafts and publish them. Redraft the eight wording-less stubs with the model once, then publish them the same way.

## Capabilities

### New Capabilities
- None.

### Modified Capabilities
- `weekly-catalogue-update`: "Owner-confirmed facts are flagged" changes. Drafts get no plans, and the app never shows unconfirmed plans.

## Impact

- `scripts/weekly-update/draft-entries.ts`: plans empty, no `# OWNER: confirm plans` comment.
- The app wherever feature plans are rendered (Radar feed card, story overlay, route plan note): the empty-plans fallback.
- `pipeline/catalogue.yaml`: the one-off clean-up.
- No new model calls in the weekly job. The one-off redraft uses at most 8 calls.
