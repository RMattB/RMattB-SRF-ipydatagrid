# Project Terminology

<!-- 
  Vale enforcement: .vale/styles/Vocab/datagrid/
  Keep these in sync manually (they're small)
-->

## Disambiguation Rules

### ❌ Forbidden: "cell", "Jupyter cell"
**Reason:** Ambiguous - could mean grid cell or notebook cell

**Use Instead:**
* `grid cell` - a cell in the data grid (spreadsheet-like cell)
* `notebook cell` - a code/markdown cell in the notebook

**Examples:**

❌ Bad:
```
focus on a cell
delete the cell
enter value in cell
```

✅ Good:
```
focus on a grid cell
delete the notebook cell
enter value in grid cell
```

## Allowed Terms

### Grid/Spreadsheet Context
* `grid cell` - individual cell in the data grid
* `grid-cell` - hyphenated form used in DOM ids and CSS selectors (e.g. `shift-grid-cell-widget`)
* `cell value` - the value/content of a grid cell (context makes it clear)
* `cell editing` - editing a grid cell (context makes it clear)

### Jupyter Context
* `notebook cell` - code or markdown cell in the notebook
* `code cell` - notebook cell containing code
* `markdown cell` - notebook cell containing markdown
* ~~`Jupyter cell`~~ - deprecated alias for `notebook cell`; use `notebook cell` instead

## Other Terminology

### Preferred Terms
* `data grid` or `spreadsheet` - not just "grid"
* `IPyReact` - capital I, capital P, capital R
* `ipydatagrid` - all lowercase (Python package name)
* `JupyterLab` - capital J, capital L
* `JupyterLite` - capital J, capital L

### Consistency Rules
* Use "Gherkin" not "gherkin" when referring to the language
* Use "behavioral tests" not "behavior tests" or "behaviour tests"
* Use "user story" singular, "user stories" plural

## Rationale

### Why "cell" is forbidden
In this project, we work with both:
1. **Jupyter notebooks** - which have cells (notebook cells, code cells, markdown cells)
2. **Data grids** - which have cells (spreadsheet-like grid cells)

Using just "cell" creates confusion about which type is meant. Always specify which one you're referring to.

## Enforcement

This terminology is automatically enforced by:
* Vale (prose linting) - checks markdown files
* `scripts/lint.sh` - checks Python strings, JavaScript strings, and all documentation
* Pre-commit hooks (if configured)

See `LINTING.md` for details on how to run the linters.

## Adding New Rules

1. Add the new rule to this file
2. Run `make lint` to sync to Vale vocab files
3. The linter will start checking the new rule automatically
