# privacy-promises Specification

## Purpose
Keeps Onramp's privacy promises honest: what the site may collect, which analytics may run, and that DATA.md and the privacy page always say the same thing.

## Requirements

### Requirement: Cookieless visitor analytics only
The site SHALL run no analytics, tag or tracking script other than Cloudflare Web Analytics. It SHALL set no cookies and SHALL NOT store visitor IPs, user text or any personal data. The Content Security Policy SHALL allow only `https://static.cloudflareinsights.com` as an extra script source and only `https://cloudflareinsights.com` as an extra connect target for analytics.

#### Scenario: Page view counted
- **WHEN** a visitor opens any page
- **THEN** Cloudflare Web Analytics may count the page view and referrer, and no cookie is set

#### Scenario: Another tracker added
- **WHEN** a change adds any other analytics or tracking script or host
- **THEN** it is rejected unless a new OpenSpec change approved by the owner allows it

### Requirement: Privacy copy matches DATA.md
`DATA.md` and the privacy page SHALL state what is collected in the same words, including that Cloudflare Web Analytics counts page views without cookies. Any change to either SHALL update both in the same pull request.

#### Scenario: Policy changes
- **WHEN** `DATA.md` changes
- **THEN** the privacy page copy is updated word for word in the same pull request
