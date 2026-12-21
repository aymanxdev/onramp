## MODIFIED Requirements

### Requirement: Fixed list of official sources
The job SHALL read its sources only from `pipeline/sources.yaml`. Each source SHALL name an id, a URL on an allowed official host and a parser. The initial list SHALL include the Claude support release notes, claude.dev, anthropic.com/news and the Claude Code changelog. A source MAY set `pages` from 1 to 10 (default 1); the job SHALL then also read that source URL with `page=2` up to `page=N` added, merge the items and drop duplicate keys. If any page fails to fetch or parse, the whole source SHALL count as failed for that run.

#### Scenario: Source on a disallowed host
- **WHEN** `pipeline/sources.yaml` lists a URL whose host is not on the allowed host list
- **THEN** validation fails locally and in CI before the workflow can use it

#### Scenario: Busy week across pages
- **WHEN** the release notes source sets `pages: 8` and 45 entries were posted since the last run
- **THEN** all 45 are read and compared with the snapshot, not only the 20 on the first page

#### Scenario: One page fails
- **WHEN** page 3 of a paged source fails to fetch
- **THEN** no item from that source is proposed or recorded as seen, and the source problem is reported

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
