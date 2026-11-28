# Spec Delta

## Purpose

How the public, account-free API protects the operator's AI budget and the free KV quota from scripted use, and how it behaves when those protections or KV itself fail.

## ADDED Requirements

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

### Requirement: Per-visitor limits are enforced atomically
Per-visitor limits on `POST /api/route` model calls and on `POST /api/tick` SHALL be enforced by a counter that cannot be overshot by concurrent requests. A burst of parallel requests from one visitor SHALL get no more allowance than the same requests sent one at a time.

#### Scenario: Parallel burst on the AI path
- **WHEN** one visitor sends 50 ambiguous `POST /api/route` requests at the same moment
- **THEN** no more of them reach the model than the per-visitor limit allows

#### Scenario: Scripted ticks
- **WHEN** one visitor sends `POST /api/tick` requests faster than the per-visitor tick limit
- **THEN** the excess requests are rejected with a rate-limit error and write nothing to KV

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
