# Linting Guide

## Overview
This project uses a comprehensive linting setup to maintain code quality and terminology consistency.

## Quick Start

### Run All Linters
```bash
./scripts/lint.sh
```

or

```bash
make lint
```

### Get Help
```bash
./scripts/lint.sh --help
```

## What Gets Checked

### 1. Terminology Consistency
* **Ambiguous "cell"** - Must use "grid cell" or "notebook cell"
* Automatically syncs from `TERMINOLOGY.md` to Vale vocab
* Checks Python strings, JavaScript strings, and markdown

### 2. Prose (Markdown)
* Vale checks documentation and Gherkin scenarios
* Enforces terminology rules
* Configuration: `.vale.ini`

### 3. Python Code
* Ruff or Flake8 (if installed)
* Checks code style and quality

### 4. JavaScript Code
* ESLint (if configured in package.json)
* Checks code style and quality

### 5. CSS
* Stylelint (if installed)
* Enforces rem units (2 significant digits)
* Enforces HSL colors (hue: 2 sig digits, saturation/luminance: 1 sig digit)

### 6. Gherkin Syntax
* Verifies proper Given/When/Then/And keywords
* Checks for consistent first-person perspective

## Installation

### Required
```bash
# Core linting script (no installation needed)
chmod +x scripts/lint.sh
```

### Optional Linters
```bash
# Vale (prose linting)
brew install vale
# or
pip install vale

# Ruff (Python - recommended)
pip install ruff

# Flake8 (Python - alternative)
pip install flake8

# ESLint (JavaScript)
npm install -D eslint

# Stylelint (CSS)
npm install -D stylelint stylelint-config-standard
```

## Configuration Files

```
datagrid-react/
├── .vale.ini                          # Vale configuration
├── .vale/
│   └── styles/
│       └── Vocab/
│           └── datagrid/
│               ├── accept.txt         # Auto-generated from TERMINOLOGY.md
│               └── reject.txt         # Auto-generated from TERMINOLOGY.md
├── TERMINOLOGY.md                     # Source of truth for project terminology
├── scripts/
│   └── lint.sh                        # Main linting wrapper
└── Makefile                           # Convenience targets
```

## How It Works

1. **Sync Terminology** - Extracts terms from `TERMINOLOGY.md` to Vale vocab files
2. **Check Code Strings** - Grep-based search for ambiguous "cell" usage
3. **Run Vale** - Prose linting on markdown files
4. **Run Language Linters** - Python, JavaScript, CSS as available
5. **Check Gherkin** - Validates scenario syntax

## CI Integration

### GitLab CI

Add to `.gitlab-ci.yml`:

```yaml
lint:
  stage: test
  image: python:3.11
  before_script:
    - apt-get update && apt-get install -y wget
    - wget https://github.com/errata-ai/vale/releases/download/v2.29.0/vale_2.29.0_Linux_64-bit.tar.gz
    - tar -xvzf vale_2.29.0_Linux_64-bit.tar.gz -C /usr/local/bin
  script:
    - chmod +x scripts/lint.sh
    - ./scripts/lint.sh
  only:
    - merge_requests
    - main
```

### GitHub Actions (Alternative)

Add to `.github/workflows/lint.yml`:

```yaml
name: Lint
on: [push, pull_request]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Install Vale
        run: brew install vale
      - name: Run linters
        run: ./scripts/lint.sh
```

## Pre-commit Hook

Install as git hook:

```bash
# .git/hooks/pre-commit
#!/bin/bash
./scripts/lint.sh
```

Make executable:
```bash
chmod +x .git/hooks/pre-commit
```

## Terminology Rules

See `TERMINOLOGY.md` for full rules. Key points:

* ❌ **Never** use just "cell" - it's ambiguous
* ✅ **Always** specify "grid cell" or "notebook cell"
* The linter automatically checks all code strings and documentation

## Fixing Issues

### Ambiguous "cell" errors
```bash
# Bad
"focus on a cell"

# Good
"focus on a grid cell"
```

### Gherkin errors
```bash
# Bad
* focus on a cell
* enter value

# Good
* Given I focus on a grid cell
* When I enter a grid cell value
* Then the value should be saved
```

## Help

Run with `--help` flag to see all options:
```bash
./scripts/lint.sh --help
```

## Troubleshooting

### "Vale not found"
Install Vale or skip prose linting (script continues without it).

### "Command not found" errors
Install the specific linter or it will be skipped automatically.

### False positives
Update `TERMINOLOGY.md` to add exceptions, then run `make lint` to sync.

## Adding New Rules

1. Update `TERMINOLOGY.md` with new forbidden/allowed terms
2. Run `make lint` - it auto-syncs to Vale vocab
3. For complex rules, add to `.vale/styles/datagrid/`

## Performance

The lint script is designed to be fast:
* Uses `grep` for most checks (very fast)
* Only runs linters that are installed
* Skips files in `.venv`, `venv`, `node_modules`
* Exits on first error (use `set -e`)

## References

* Vale documentation: https://vale.sh/
* Gherkin syntax: https://cucumber.io/docs/gherkin/reference/
* Project terminology: `TERMINOLOGY.md`
