# Thread Log: 2026-05-21 - Context Rebuild

## Summary
Context rebuilt from project files at session start.

## Conversation

### User
create context from project

### Dobby LLM
Read all project files: README.md, DEVELOPMENT.md, TERMINOLOGY.md, LINTING.md,
Makefile, features/read_datagrid.feature, tests/test_notebook.py,
tests/step_defs/test_read_steps.py, tests/samples.csv,
scripts/create_notebook.py, scripts/lint.sh,
threads/2026-05-20-context-rebuild-cleanup.md,
threads/2026-05-19-imperative-declarative-discussion.md.

---

## Full Context

### Project Identity
Farm data input tool - augmented Jupyter ipydatagrid with React.

Goals:
* Ease farm data entry bottleneck
* Spreadsheet UX with outliner, version control, and task management features
* Data sovereignty, offline support, open source, self-hostable

### Tech Stack
* Runtime: Python 3.10.12 in `.venv/`
* Framework: IPyReact 0.5.0 (React 18 only)
* React: 18.2.0, pinned via JupyterLab staging resolutions (`^18.2.0`)
* Data grid: ipydatagrid 1.4.0
* Data: pandas (DataFrames from CSV)
* Notebook: JupyterLab / JupyterLite
* Testing: pytest-bdd (behavioral) + testbook 0.4.2 (notebook)
* Linting: Vale (prose), Ruff/Flake8 (Python), ESLint (JS, optional), Stylelint (CSS, optional)
* Node.js: optional, dev tooling only (ESLint/Prettier), version pinned in `.nvmrc`

### File Structure
```
datagrid-react/
  README.md                         Project goals, features, user stories, tech stack
  DEVELOPMENT.md                    Install, workflow, troubleshooting
  TERMINOLOGY.md                    Disambiguation rules (grid cell vs Jupyter cell)
  LINTING.md                        Linting guide
  Makefile                          Convenience targets
  notebook.ipynb                    Main notebook (created by make notebook)
  package-lock.json                 Node lockfile (optional tooling)
  .nvmrc                            Node version pin
  .vale.ini                         Vale prose linter config
  .vale/styles/Vocab/datagrid/
    accept.txt                      Auto-generated from TERMINOLOGY.md
    reject.txt                      Auto-generated from TERMINOLOGY.md
  features/
    read_datagrid.feature           Gherkin: Feature Read scenarios
  tests/
    __init__.py
    samples.csv                     Sample farm data (2 rows, 11 columns)
    test_notebook.py                Testbook tests (5 tests)
    step_defs/
      __init__.py
      test_read_steps.py            pytest-bdd step definitions (all stubs)
  scripts/
    create_notebook.py              Creates notebook.ipynb if missing
    lint.sh                         Main linting wrapper
  threads/                          Session logs (historical records)
```

### Data Structure
`tests/samples.csv` columns (11):
`category`, `item or task`, `supplier`, `each`, `qty`, `ext`, `shipping`, `notes`,
`urgency`, `importance`, `sop`

Row 1: `example, cover fence berms with barrier, have, 0, 1, 1, none, -, 4, 4, new`
Row 2: `test, test, test, 2, 2, 2, test, test, 2, 2, test`

### Critical Terminology Rule
Never use bare "cell" - always specify:
* `grid cell` - a cell in the data grid (spreadsheet)
* `Jupyter cell` - a code or markdown cell in the notebook

Enforced by: Vale vocab (`.vale/styles/Vocab/datagrid/`), `scripts/lint.sh` grep checks.

### Current State
* Feature Read: Gherkin scenarios written, step definitions are stubs (all `pass`)
* 5 testbook tests in `tests/test_notebook.py` - pass when notebook.ipynb exists
  * Note: `test_row_2_category` asserts `"exampleX"` but CSV has `"example"` - intentional
    failure marker or bug (see file)
* BDD step defs: scaffolded, no browser automation yet
* No Git remote configured (local only)
* No `.vale.ini` present (Vale skips gracefully)

### Notebook Content (notebook.ipynb)
```python
# Augmented ipydatagrid with React
import ipyreact
import ipydatagrid
from ipydatagrid import DataGrid
import pandas as pd

# Load sample data
df = pd.read_csv("tests/samples.csv")
grid = DataGrid(df, base_column_size=(6*16))
grid
```

### Common Commands
```bash
source .venv/bin/activate       # Activate venv
make install                    # Install all dependencies
make notebook                   # Create + open notebook.ipynb
make lint                       # Run all linters
make test                       # Run all pytest tests
make test-bdd                   # Run behavioral tests (pytest-bdd)
make test-notebook              # Run notebook tests (testbook)
make clean                      # Remove __pycache__, .pytest_cache, etc.
```

### Feature Roadmap
1. Read - Gherkin + stubs done
2. Update - user stories written in README.md
3. Create - user stories written in README.md
4. Delete - user stories written in README.md
5. Organize - user stories written in README.md (row reorder, hierarchical categories)
6. Work Offline
7. Visualize
8. Schedule

### Key History (from thread logs)
* 2026-04-21: Context setup, initial structure
* 2026-04-27: Thread logging clarification
* 2026-04-28: Gherkin formatting fixes
* 2026-04-29: Grid cell / Jupyter cell terminology established
* 2026-04-30: nbbdd experiment, git workflow
* 2026-05-01: pytest-bdd and nbcelltests setup
* 2026-05-04: nbcelltests fail attempt
* 2026-05-07: Context rebuild, nbcelltests clarification
* 2026-05-19: Imperative/declarative discussion; paradigm matrix
* 2026-05-20: Context rebuild; switched nbcelltests to testbook; deleted memory/MEMORY.md;
  documented React 18 pinning; removed build-lab; general cleanup

### Open To-Dos (from README.md)
* Add cols for subcategory and sub-subcategory
* Add cols for notes label and value 1, 2, 3
* Vale config `.vale.ini` missing (lint handles gracefully)
* requirements.txt if helpful
* Improve terminology linting with AST string checking (current grep catches double-quotes only)

### Agent Guidelines Reference
See `>~/.claude/agents.md` directly. Do not copy into this file.

## Files Modified
* threads/2026-05-21-context-rebuild.md - created (this file)

## Context Stats
* Estimated session tokens at log time: ~12,000
