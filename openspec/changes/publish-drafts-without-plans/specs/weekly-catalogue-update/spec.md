## MODIFIED Requirements

### Requirement: Owner-confirmed facts are flagged
A drafted entry SHALL have no `plans`; plans are only ever set by the owner. Every drafted entry SHALL carry a `# OWNER: confirm availability` comment. A model-drafted entry with a surface SHALL be published; a stub entry SHALL stay a draft.

#### Scenario: Plans defaulted
- **WHEN** an entry is drafted for a feature on the Cowork surface
- **THEN** its `plans` list is empty and it is published

#### Scenario: Stub stays hidden
- **WHEN** an item gets a stub entry because the model failed or the cap was reached
- **THEN** the entry stays a draft

## ADDED Requirements

### Requirement: Unconfirmed plans are never shown
Wherever the app shows a feature's plans, a feature with no plans SHALL show "Check plans on the official page" linking to its `officialUrl` instead of any plan names.

#### Scenario: Feature without plans on the Radar
- **WHEN** a published feature has an empty `plans` list
- **THEN** the Radar shows "Check plans on the official page" with the official link and no plan names
