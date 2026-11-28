# catalogue-links Specification

## Purpose
Makes sure every link Onramp shows or opens from the catalogue points at an allowed official host over https, checked when the catalogue is built and again when the page renders it.

## Requirements

### Requirement: Every catalogue link is validated
Catalogue validation SHALL check every URL field the app renders or opens, including `officialUrl`, step `href` and surface `openUrl`, against the allowed official hosts. A URL that fails SHALL fail validation locally and in CI.

#### Scenario: Surface open link on another host
- **WHEN** a surface's `openUrl` points at a host that is not on the allowed list
- **THEN** catalogue validation fails

### Requirement: Catalogue links are https only
Catalogue validation SHALL reject any catalogue URL whose scheme is not `https`.

#### Scenario: Plain http link
- **WHEN** an entry's `officialUrl` starts with `http://`
- **THEN** catalogue validation fails

### Requirement: The app renders only https links from data
The app SHALL render a catalogue URL as a link or open it only when its scheme is `https`. Any other value SHALL render as plain text with no link and SHALL NOT be opened.

#### Scenario: Unexpected scheme reaches the app
- **WHEN** catalogue data contains a `javascript:` or `data:` URL
- **THEN** the app shows no clickable link for it and never opens it
