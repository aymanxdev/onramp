# Proposal

## Why

Onramp has no idea how many people visit or where they come from, so the owner cannot tell whether posting it anywhere works. The current counters only see actions inside the app. Cloudflare Web Analytics, which the owner has enabled on the Pages project, counts page views and referrers without cookies, fingerprinting or storing IPs, and is free. It does load one Cloudflare script, which the privacy page currently rules out, and the security policy blocks it.

## What Changes

- Allow Cloudflare Web Analytics, and only it, in the Content Security Policy: `https://static.cloudflareinsights.com` in `script-src`, `https://cloudflareinsights.com` in `connect-src`.
- Update `DATA.md`, the privacy page and the How it works copy in the same PR: still no cookies, no personal data, no user text; the only third-party script is Cloudflare Web Analytics, which counts page views without cookies.
- No other analytics, tag or tracking script is allowed.

## Capabilities

### New Capabilities
- `privacy-promises`: what the site may collect and which analytics may run.

### Modified Capabilities
- None.

## Impact

- `app/public/_headers`, `DATA.md`, `app/src/content/privacy.ts`, `app/src/content/how.ts`, the two briefs' privacy lines.
- No app code, no new counters, no cost.
