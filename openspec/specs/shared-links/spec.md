# shared-links Specification

## Purpose
Limits what a link someone else made can make Onramp show or do, so a crafted link cannot dress up an attacker's words as Onramp's, spend the AI budget on the visitor's behalf, or move typed text somewhere public.

## Requirements

### Requirement: Prompt card values are limited to the route's placeholders
A prompt card link SHALL fill only placeholders that the card's own prompt defines. Values for any other key SHALL be ignored. An unknown or malformed value parameter SHALL show the card with its default placeholders, never an error page.

#### Scenario: Extra key in the link
- **WHEN** a card link carries a value for a key the card's prompt does not use
- **THEN** that value is not shown anywhere on the card or copied with it

#### Scenario: Garbled value parameter
- **WHEN** a card link carries a value parameter that does not decode
- **THEN** the card shows its default placeholders

### Requirement: Prompt card values are size-capped and plain
The encoded value parameter SHALL be capped at 2,000 characters and each placeholder value at 200 characters. A placeholder value SHALL be a single line and SHALL NOT contain a link. A value that breaks these rules SHALL be dropped, so its placeholder shows its default.

#### Scenario: Oversized link
- **WHEN** a card link's value parameter is longer than 2,000 characters
- **THEN** all values are ignored and the card shows its default placeholders

#### Scenario: Value with a link
- **WHEN** a placeholder value contains a URL such as `https://evil.example`
- **THEN** that value is dropped and the placeholder shows its default

### Requirement: Opening a link never calls the model by itself
Opening a URL directly, whether typed, pasted or followed from elsewhere, SHALL NOT send text to `POST /api/route`. The text from such a URL MAY fill the Type it box, but the visitor SHALL have to submit it inside the app.

#### Scenario: Cold link with text and an auto-run flag
- **WHEN** a visitor opens a Type it URL that carries text and an auto-run flag
- **THEN** the text appears in the box and no request is sent until the visitor submits

#### Scenario: Submit inside the app
- **WHEN** a visitor types text and presses submit
- **THEN** the request is sent as today

### Requirement: Report link does not carry typed text
The "report a wrong route" link SHALL NOT include the visitor's typed text in the GitHub issue it opens, either directly or inside an encoded route link. It MAY include the route's surface and use case ids.

#### Scenario: Report from a Type it route
- **WHEN** a visitor who reached a route through Type it opens the report link
- **THEN** the prefilled issue contains no part of what they typed
