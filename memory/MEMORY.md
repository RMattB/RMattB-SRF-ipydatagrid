# Project Memory

## Project Identity
**Name:** datagrid-react  
**Goal:** Augment Jupyter ipydatagrid with React for farm data input  
**Status:** Early development (prototype phase)  
**Started:** 2026-04-21

## Core Mission
Ease farm data input bottleneck with: spreadsheet UX, outliners, version control, auditing, task management, data sovereignty (offline-first, browser-only execution).

## Tech Stack
**Required:** Python 3.9+, IPyReact, ipydatagrid, pandas, JupyterLab, JupyterLite  
**Optional:** Node.js (dev tooling only), nvm  
**Testing:** pytest-bdd (behavioral), nbcelltests (notebook cells), pytest-splinter (browser)  
**Why IPyReact:** Active maintenance, JupyterLite support, zero build setup, widget composition. See threads/react-integration-comparison.md

## Critical Conventions

### Terminology
**Never use ambiguous "cell"** - Always specify:
- ✅ `grid cell` (spreadsheet)
- ✅ `Jupyter cell` (notebook code/markdown)
- ❌ Never just `cell` alone
- Enforced by `scripts/lint.sh`

### Code Style
- **CSS:** `rem` units (2 sig digits), `hsl()` colors (H:2, S/L:1 sig digits)
- **Gherkin:** Given/When/Then/And keywords, first-person ("I" not "the user")
- **Markdown:** ATX headings, asterisks for lists

### Development
```bash
make install          # Create venv, install deps
source .venv/bin/activate
make notebook         # Create and open notebook (preserves existing)
make lint            # Run all linters
make test-bdd        # Run behavioral tests
make test-notebook   # Run notebook cell tests
make lint-notebook   # Lint notebook cells
make build-lab       # Build JupyterLab extensions (stop JupyterLab first)
```

## Key Decisions

1. **Python-only Runtime** (2026-04-28) - Node.js optional, IPyReact uses in-browser transpilation
2. **Terminology Enforcement** (2026-04-29) - TERMINOLOGY.md → Vale vocab, lint Python/JS/markdown strings
3. **CSS Standardization** (2026-04-28) - rem/HSL for accessibility
4. **Version Management** - Test-first, pin working versions in requirements.txt
5. **Git Editor** - `git config --global core.editor nano` (user only, not Claude LLM)
6. **Testing Tools** (2026-05-01) - pytest-bdd for behavioral (Gherkin), nbcelltests for cell tests

## Current Status
**Completed:** Project structure, tech stack, research, linting, docs, sample data, testing frameworks (pytest-bdd, nbcelltests)  
**In Progress:** User stories (Feature: Read), notebook implementation, writing behavioral tests  
**Not Started:** IPyReact implementation, React augmentation, version control features

## Feature Roadmap
1. **Read** - Display grid, load CSV data ✅
2. **Update** - Edit grid cell values
3. **Create** - Auto-create blank rows, keyboard shortcuts
4. **Delete** - Delete grid cell contents and rows
5. **Organize** - Reorder rows, hierarchical categories
6. **Augment** - Version control UI, audit trail, task management, outliner view

## TODO
1. AST-based string checking (grep misses single quotes, f-strings, docstrings)
2. Add notes columns (label + values 1,2,3)
3. Fill in pytest-bdd step definitions (currently TODOs)
4. Add more nbcelltests cell tests to notebook

## Claude LLM Limitations

### Git: Cannot Use Interactive Editors
❌ `git rebase -i`, `git commit` (without -m), any interactive terminal input  
✅ **Use instead:**
```bash
GIT_SEQUENCE_EDITOR="sed -i '2s/pick/squash/'" git rebase -i <commit>
git reset --soft <commit> && git commit --amend
```

## Anti-Patterns

### ❌ Don't
1. Ambiguous "cell" without qualifier
2. `px` units or hex colors in CSS
3. Gherkin without Given/When/Then/And or using third-person
4. Guess file paths (use grep/find_path)
5. Interactive git rebase without workaround
6. Jupyter-React (abandoned), Jupyter UI for widgets

### ✅ Do
1. "grid cell" or "Jupyter cell" always
2. `rem` (2 sig digits), `hsl()` (H:2, S/L:1)
3. First-person Gherkin with proper keywords
4. Search before reading
5. Non-interactive git commands
6. IPyReact for React integration
7. KISS principle

## File Structure
```
datagrid-react/
├── README.md, GETTING_STARTED.md, TERMINOLOGY.md, LINTING.md
├── Makefile, .nvmrc, .gitignore
├── scripts/ (lint.sh, create_notebook.py)
├── features/ (Gherkin .feature files)
├── tests/ (step_defs/, samples.csv)
├── threads/ (conversation logs, research)
└── memory/ (this file)
```

## Resources
**Internal:** README.md, GETTING_STARTED.md, TERMINOLOGY.md, LINTING.md, threads/  
**External:** [IPyReact](https://github.com/widgetti/ipyreact), [Docs](https://ipyreact.readthedocs.io/), [AnyWidget](https://anywidget.dev/), [ipydatagrid](https://github.com/jupyter-widgets/ipydatagrid), [JupyterLite](https://jupyterlite.readthedocs.io/), [Gherkin](https://cucumber.io/docs/gherkin/reference/)

## Thread History
- 2026-04-21: Initial setup, agent guidelines
- 2026-04-27: React integration research
- 2026-04-28: Gherkin fixes, CSS standardization
- 2026-04-29: Terminology linting, development setup
- 2026-04-30: nbbdd experiment (reverted), git workflow
- 2026-05-01: pytest-bdd and nbcelltests setup

## Context Stats
| Date | Tokens Used | Remaining | % | Notes |
|------|-------------|-----------|---|-------|
| 2026-04-28 | 101,163 | 98,837 | 51% | CSS work |
| 2026-04-29 | 140,629 | 59,371 | 70% | Linting setup |
| 2026-05-01 | 157,993 | 42,007 | 79% | Testing tools setup |

## Agent Guidelines
Source: `>~/.claude/agents.md`  
- Refer to self as "Claude LLM"
- **Thread logs:** Daily files in /threads, silently update after each exchange, include context stats
- **End of day:** Update with last 4 hours content even if after midnight
- **Context file changes:** Backup with `.md-YYYY-MM-DD-three-word-summary`
- **Tone:** Easy on exclamation points, witty puns marked as intended
- **Markdown:** ATX headings (no blank lines after, no trailing colons), asterisks for lists, 2-space indent, indent text under headings
- **Testing:** Behavioral TDD with Gherkin, Selenium for browser output

## Testing Tools (Added 2026-05-01)

### pytest-bdd (Behavioral Testing)
- **Setup:** `make init-bdd`, `make install`
- **Run:** `make test-bdd`
- **Format:** Gherkin features + Python step definitions
- **Location:** `features/*.feature`, `tests/step_defs/*.py`
- **Status:** Working, 2 example scenarios passing

### nbcelltests (Notebook Cell Testing)
- **Setup:** `make install`, `make build-lab` (stop JupyterLab first)
- **Run:** `make test-notebook`, `make lint-notebook`
- **UI:** Property Inspector (gear icon, upper right in JupyterLab)
- **Format:** Tests in cell metadata (travel with notebook)
- **Workflow:** Run cells → select cell → add test → save button → save notebook → stop JupyterLab → run tests
- **Status:** Working, lint functional, test passing
- **Fix:** Use absolute path `$$(pwd)/notebook.ipynb` in Makefile
- **Note:** `scripts/create_notebook.py` preserves existing notebook

**Last Updated:** 2026-05-01 by Claude LLM
