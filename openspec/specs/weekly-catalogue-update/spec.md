# weekly-catalogue-update Specification

## Purpose
A weekly job that reads a fixed list of official Claude sources, finds new items, drafts catalogue and changelog entries, and opens one pull request for the owner to check and merge.

## Requirements

### Requirement: Weekly schedule and manual run
The `weekly-update` workflow SHALL run every Monday at 07:00 UK time and on manual dispatch, only against `main`. It SHALL NOT run on `pull_request` or `push` events.

#### Scenario: Scheduled run
- **WHEN** it is Monday 07:00 UK time
- **THEN** the workflow runs once against the head of `main`

#### Scenario: Pull request from a fork
- **WHEN** anyone opens or updates a pull request, including from a fork
- **THEN** the workflow does not run and its secrets are not exposed

### Requirement: Fixed list of official sources
The job SHALL read its sources only from `pipeline/sources.yaml`. Each source SHALL name an id, a URL on an allowed official host and a parser. The initial list SHALL include the Claude support release notes, claude.dev, anthropic.com/news and the Claude Code changelog.

#### Scenario: Source on a disallowed host
- **WHEN** `pipeline/sources.yaml` lists a URL whose host is not on the allowed host list
- **THEN** validation fails locally and in CI before the workflow can use it

### Requirement: Detect only new items
The job SHALL split each source into dated items, each with a stable key, a title, a date and an item URL. It SHALL compare them with that source's committed snapshot in `pipeline/snapshots/`. An item SHALL count as new only if its key is absent from the snapshot on `main`.

#### Scenario: Nothing new
- **WHEN** no source has items missing from its snapshot
- **THEN** the job opens no pull request, edits no open one, and finishes successfully

#### Scenario: Earlier weekly PR not yet merged
- **WHEN** new items exist and a `[Weekly update]` pull request from a previous week is still open
- **THEN** the job rebuilds that same branch from `main`, includes every item still missing from the snapshots on `main`, and updates the existing pull request instead of opening another

### Requirement: Capped AI drafting
For each new item from a `release-notes` source the job SHALL draft one `features` entry and one `changelog` entry, using the adapter function `draftCatalogueEntry`. Items from `news`, `blog` and `changelog` sources SHALL get a changelog entry only, with no model call and no `features` entry. The job SHALL make at most 120 model calls per run. Release-note items beyond the cap, or that the model fails to draft, SHALL get a plain stub entry instead.

#### Scenario: Cap reached
- **WHEN** a run has 125 new release-note items
- **THEN** the first 120 are drafted with the model, the remaining 5 get stub entries, and the pull request body says so

#### Scenario: No AI credentials configured
- **WHEN** the AI secrets are missing
- **THEN** every new release-note item gets a stub entry and the pull request is still opened

#### Scenario: Company news post
- **WHEN** a new item comes from the `anthropic-news` source
- **THEN** it gets a changelog entry with the source title, date and link, no `features` entry is written, and no model call is made for it

#### Scenario: Blog post
- **WHEN** a new item comes from the `claude-dev` blog source
- **THEN** it gets a changelog entry only, and no model call is made for it

### Requirement: Dates and links come from the source
Entry dates (`shippedOn`, changelog `date`) and links (`officialUrl`, changelog `url`) SHALL be copied from the source item, never from model output.

#### Scenario: Model returns a different link
- **WHEN** the model output contains a URL or a date
- **THEN** the drafted entry uses the source item's URL and date, and ignores the model's

### Requirement: Model output is limited to wording
Model output SHALL only fill wording fields (`name`, `plainWords`, `whatItIs`, `whoItIsFor`, `forChips`, `bullets`, `tryPrompt`, `pitfalls`), a `surface` guess and `introduces` ids. A guess or id that does not match an existing catalogue id SHALL be dropped.

#### Scenario: Model invents a surface
- **WHEN** the model's surface guess is not an existing surface id
- **THEN** the entry gets no surface and an `# OWNER: choose surface` comment

### Requirement: Owner-confirmed facts are flagged
A drafted entry SHALL have no `plans`; plans are only ever set by the owner. Every drafted entry SHALL carry a `# OWNER: confirm availability` comment. A model-drafted entry with a surface SHALL be published; a stub entry SHALL stay a draft.

#### Scenario: Plans defaulted
- **WHEN** an entry is drafted for a feature on the Cowork surface
- **THEN** its `plans` list is empty and it is published

#### Scenario: Stub stays hidden
- **WHEN** an item gets a stub entry because the model failed or the cap was reached
- **THEN** the entry stays a draft

### Requirement: Untrusted source text
Fetched page text SHALL be treated as untrusted data. Model output SHALL be validated against a strict schema, with length limits on every field, before use. It SHALL be written through a YAML serialiser, never by string concatenation, and SHALL NOT contain em or en dashes.

#### Scenario: Prompt injection in a release note
- **WHEN** a source item contains instructions aimed at the model
- **THEN** any output that fails the schema or limits is discarded and the item gets a stub entry

### Requirement: Self-validation before publishing
Before pushing its branch, the job SHALL run catalogue validation, the data build, the no-dashes check and the unit tests. If any of them fails, it SHALL drop the model drafts, retry with stub entries only, and report the failure in the pull request body. It SHALL then trigger the `ci` workflow on its branch.

#### Scenario: Draft breaks validation
- **WHEN** a drafted entry makes catalogue validation fail
- **THEN** the job replaces the drafts with stubs, passes validation, opens the pull request, and states which item failed and why

### Requirement: One clearly named pull request
The job SHALL open or update exactly one pull request. It SHALL be titled `[Weekly update] YYYY-MM-DD: N new items`, where the date is the run date in UK time and N is the number of new items. It SHALL be assigned to the owner and labelled `catalogue`. The body SHALL list every item with its source, its link and the facts the owner must confirm, plus any items that may affect existing routes.

#### Scenario: Title format
- **WHEN** the run on 19 October 2026 finds 4 new items
- **THEN** the pull request title is `[Weekly update] 2026-10-19: 4 new items`

#### Scenario: Merging publishes
- **WHEN** the owner merges the pull request
- **THEN** the snapshots on `main` include the merged items, the next run does not propose them again, and Cloudflare deploys the updated catalogue

### Requirement: Quiet failure handling
A source that cannot be fetched or parsed SHALL NOT fail the workflow. It SHALL be listed in the pull request body when there is one. Only a source that has failed on two consecutive runs SHALL open or update a single issue titled `[Weekly update] source problem`. The workflow run itself SHALL finish successfully unless the job's own code crashes.

#### Scenario: One source down for one week
- **WHEN** claude.dev times out on one run
- **THEN** the other sources are processed, the run succeeds, and no issue is opened

#### Scenario: Source down two weeks running
- **WHEN** the same source fails on two consecutive runs
- **THEN** the single `[Weekly update] source problem` issue is opened, or updated if it already exists

### Requirement: News lines flagged for review
The weekly pull request body SHALL mark every changelog line that came from a `news` source, so the owner can delete lines that are not about Claude before merging.

#### Scenario: Off-topic news post
- **WHEN** a run includes a news post about an office opening
- **THEN** its row in the pull request says it is a news changelog line to delete if it is not about Claude

### Requirement: Unconfirmed plans are never shown
Wherever the app shows a feature's plans, a feature with no plans SHALL show "Check plans on the official page" linking to its `officialUrl` instead of any plan names.

#### Scenario: Feature without plans on the Radar
- **WHEN** a published feature has an empty `plans` list
- **THEN** the Radar shows "Check plans on the official page" with the official link and no plan names

### Requirement: Paged sources
A source MAY set `pages` from 1 to 10 (default 1). The job SHALL then also read that source URL with `page=2` up to `page=N` added, merge the items and drop duplicate keys. If any page fails to fetch or parse, the whole source SHALL count as failed for that run.

#### Scenario: Busy week across pages
- **WHEN** the release notes source sets `pages: 8` and 45 entries were posted since the last run
- **THEN** all 45 are read and compared with the snapshot, not only the 20 on the first page

#### Scenario: One page fails
- **WHEN** page 3 of a paged source fails to fetch
- **THEN** no item from that source is proposed or recorded as seen, and the source problem is reported
