# dependency-pinning Specification

## Purpose
Makes sure CI and the weekly job, which holds write tokens and the Cloudflare AI token, only ever install the exact, reviewed builds of third-party Python packages.

## Requirements

### Requirement: Python dependencies install from a hash-pinned lock
CI and the weekly job SHALL install Python packages only from a committed lock file that pins each package to an exact version with its file hashes, and the installer SHALL refuse anything whose hash does not match.

#### Scenario: Tampered or new upstream release
- **WHEN** a newer or altered build of a pinned package is published
- **THEN** CI and the weekly job keep installing the pinned build, and an altered file fails the install

### Requirement: Python packages install from prebuilt files only
CI and the weekly job SHALL install Python packages from prebuilt wheels only and SHALL NOT run a package's build scripts.

#### Scenario: Package published without a wheel
- **WHEN** the pinned version is only available as a source archive
- **THEN** the install fails rather than running its build scripts

### Requirement: Lock updates go through review
Changing the lock file SHALL happen only in a pull request, and the release-age wait of at least 7 days that applies to JavaScript packages SHALL apply to Python pins too.

#### Scenario: Dependabot proposes a new PyYAML
- **WHEN** a pull request updates a pinned Python package to a version published less than 7 days earlier
- **THEN** it is not merged until that version is at least 7 days old
