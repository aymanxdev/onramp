# Design

## Context

`draft-entries.ts` sets `plans` from the guessed surface and publishes any model draft with a surface. The app renders plan names from `feature.plans` on the Radar card, the story overlay and the route plan note.

## Goals / Non-Goals

**Goals:** drafts go live without an owner check and without asserting unverified facts.

**Non-Goals:** extracting plans from official pages automatically. Considered and rejected for now, because it would relax the "AI never decides plans" rule.

## Decisions

- Plans become `[]` in drafts, and the `# OWNER: confirm plans` comment is dropped. The owner can still add plans by hand, and from then on they show as usual.
- One shared helper renders a feature's plans or the fallback link, used by every place that shows plans. The link goes through `safeHref`.
- Clean-up runs once, locally. It uses the existing drafting script on the 8 stubs with the owner's Workers AI token from `.env`. The output is checked by catalogue validation, and the PR is reviewed like a weekly update.

## Risks / Trade-offs

- A wrong surface guess can put a feature in the wrong Radar group. That is low harm, the owner can fix it, and the source link stays correct.
