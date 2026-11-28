# api-abuse-controls Specification

## Purpose
How the public, account-free API protects the operator's AI budget and the free KV quota from scripted use, and how it behaves when those protections or KV itself fail.

## Requirements

### Requirement: Bot check fails closed in production
When the environment is production and the bot check secret is not configured, `POST /api/route` SHALL treat every request as failing the bot check. Outside production a missing secret SHALL skip the check, as today.

#### Scenario: Production without the secret
- **WHEN** a request reaches `POST /api/route` in production and no bot check secret is set
- **THEN** it is rejected with the `bot-check` error and no model is called

#### Scenario: Preview without the secret
- **WHEN** a request reaches `POST /api/route` in preview or local development and no bot check secret is set
- **THEN** the bot check is skipped and the request continues

### Requirement: Health reports bot check configuration
`GET /api/health` SHALL report whether the bot check secret is configured, as a boolean, without revealing the secret.

#### Scenario: Secret set
- **WHEN** the bot check secret is configured and someone calls `GET /api/health`
- **THEN** the response says the bot check is configured and contains no part of the secret

### Requirement: Visitors are limited by network, not exact address
Per-visitor limits SHALL key on the address Cloudflare reports for the connection. An IPv6 address SHALL be reduced to its /64 prefix and an IPv4 address used whole. Client-supplied headers such as `x-forwarded-for` SHALL NOT be used. A request with no Cloudflare address SHALL NOT reach the model.

#### Scenario: Rotating addresses in one IPv6 network
- **WHEN** one machine sends requests from many addresses in the same /64
- **THEN** they all count against one per-visitor limit

#### Scenario: No Cloudflare address
- **WHEN** a request to `POST /api/route` arrives without a Cloudflare connecting address
- **THEN** it gets the deterministic route and no model is called

#### Scenario: Spoofed forwarding header
- **WHEN** a request carries an `x-forwarded-for` header
- **THEN** the header has no effect on which limit the request counts against

### Requirement: Every model call needs a fresh bot check
In production, a `POST /api/route` request SHALL reach the model only with a bot check token that passes verification and has not been used before. A replayed token SHALL fail the bot check.

#### Scenario: Replayed token
- **WHEN** a script sends the same bot check token with several requests
- **THEN** only the first can pass, and the others get the `bot-check` error

### Requirement: Per-visitor AI limit is checked before every model call
`POST /api/route` SHALL check the visitor's per-minute and per-day AI limits before calling the model, and SHALL NOT call it when either is used up. Concurrent requests MAY overshoot these limits slightly, and the daily AI budget bounds the total.

#### Scenario: Limit used up
- **WHEN** a visitor has used their daily AI limit and sends another ambiguous request
- **THEN** they get the deterministic route and no model is called

### Requirement: Running out of KV quota does not take the site down
If scripted `POST /api/tick` calls or anything else use up the KV quota, the site SHALL keep serving pages and deterministic routes, and `GET /api/stats` SHALL answer without a 500. Only counters SHALL be lost for the rest of the day.

#### Scenario: Tick flood
- **WHEN** a script sends enough ticks to exhaust the daily KV write quota
- **THEN** `POST /api/route` still returns deterministic routes and `GET /api/stats` returns a success response

### Requirement: Daily AI budget stays a hard backstop
The global daily AI budget SHALL remain in force across all visitors. Once it is reached, no further model calls SHALL be made that UTC day, and visitors SHALL still get a deterministic route.

#### Scenario: Budget reached
- **WHEN** the daily AI budget has been used up
- **THEN** `POST /api/route` answers with the deterministic route and calls no model

### Requirement: KV failure degrades to the deterministic route
If a KV read or write fails while handling `POST /api/route`, the request SHALL still return the deterministic route with a success status. A failed KV operation SHALL never open the AI path: if the budget or a limit cannot be checked, no model SHALL be called.

#### Scenario: KV quota exhausted
- **WHEN** KV rejects reads or writes for the rest of the day
- **THEN** `POST /api/route` returns the deterministic route instead of a 500, and no model is called
