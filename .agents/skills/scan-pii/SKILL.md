---
name: scan-pii
description: Scan project files or a specified directory for personally identifiable information (PII). Reports findings by file, line, text, and reason. Classifies findings as Tier 1 (project owner data) or Tier 2 (third-party data). Does not modify any files.
---

# PII Scanner

Scan the specified directory (default: `threads/`) for personally identifiable information.
Report findings only — do not redact or modify any files unless explicitly asked.

## What to look for

* Email addresses (any format)
* Full names of real people
* Usernames or handles (GitHub, GitLab, etc.)
* URLs containing account identifiers or usernames
* Absolute filesystem paths containing a username (e.g. `/home/username/`, `/Users/username/`)
* Hostnames or machine names that identify a person (e.g. `firstname-DeviceBrand-model`)
* Phone numbers
* Physical addresses
* API keys, tokens, passwords, secrets
* Numeric account IDs tied to a person (e.g. GitLab user ID in a noreply address)

## What to exclude

* Test data strings (e.g. `test-cat05`, `example`, `test-edit03`)
* Fictional or placeholder values
* Generic organizational addresses (use judgment — flag if in doubt)
* The string `[redacted]` (already sanitized)

z## Classification

Classify each finding as one of:
* **Tier 1 — project owner**: The owner's own name, username, email, machine name, or filesystem paths
* **Tier 2 — third party**: Names, emails, or usernames belonging to other real people (OSS maintainers, collaborators, etc.)

## Output format

For each finding report:
* File name
* Line number
* The exact text found
* Why it qualifies as PII
* Tier (1 or 2)

Group findings by file. If nothing is found, say "No PII found."

## Notes

* `threads/raw/` files tend to contain verbose terminal output and pip metadata — scan carefully
* `/home/username/` paths in terminal output are common Tier 1 sources
* Package metadata from `pip show` often contains Tier 2 maintainer emails
* Git log output (`Author: Name <email>`) is a common source of both tiers
* After reporting, suggest whether `git filter-repo` is needed (if PII exists in tracked files that have prior commits)
