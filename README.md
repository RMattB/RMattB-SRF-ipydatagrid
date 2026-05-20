# Augmented Jupyter ipydatagrid with React
  Rendered: /nice-md-outline-renderer.html
## Goals
  1. ease the farm data input bottleneck
  1. use familiar spreadsheet ux features to speed data creation
  1. augment ux with features from other application paradigms to organize data
      * outliners - nested lists
      * version control - revision history - auditing
      * task management
        * rationale - market, client need, enterprise
        * prerequisites - dependencies - conditions
        * parts - parents - children - subtasks - decomposition
        * specification - description
        * triage - prioritization - urgent - important
        * time - estimate - actual - tracking - scheduling - recurrence - seasonality - weather
        * cost - estimate - actual - money - budgeting - shopping
        * benefit - estimate - actual - return on investment - time saved - cost avoided - health improved
        * space - locations - geo - movement
        * delegating - assigning - work pull - skills
        * progress tracking
        * definition of done - verification - validation
        * following up - dependencies - next action - order - sequencing
## Non-functional requirements
  * security
  * privacy
  * data sovereignty
  * open source
  * maintainability
  * accessibility
  * easily self hostable
  * easily deployable as 1 static file usable in shopify page
## Nice to have requirements
  * field types / formats
    * rich text, stored as md
    * float, definable sig digits
    * currency
    * date-time
    * link
    * taxonomy term
    * image, thumb
    * audio, play
    * arithmetic formulae
  * offline support
    * bidirectional sync when network available
    * sync conflict flagging & manual resolution queue
  * visualization
    * rows & columns advanced spreadsheet features
    * kanban board
    * outline
    * entity-relation
    * venn
    * zoomable
    * morphable
    * named locations 1d vs time
    * mapped locations 2d vs time
    * mapped location cutaways 2d vs time
    * mapped location cutaways 2d vs time & weather forecast (farm at a glance)
  * scheduling automation
    * when prerequisite done, dependencies move forward in workflow
    * urgency auto-increases as due date nears, lesser of original value or days remaining?
    * due dates update based on 7-day weather predictions
    * high & low rain 24h prep suggestions
    * high & low temp 24h prep suggestions
    * high & low wind 24h prep suggestions
## Tech stack
  * usable in JupyterLab
  * later usable in JupyterLite
  * built with IPyReact, not: "Jupyter UI", "Jupyter-React", Solara, Panel (HoloViz), ReactPy, Marimo, Custom JupyterLab Extension, Plotly (jupyter-dash)
  * built with React 18 (pinned to ^18.2.0 via JupyterLab staging resolutions; IPyReact 0.5.0 supports React 18 only)
  * stored in GitLab CI
## Features > User stories > Tasks heirarchy
### Feature: Read
  #### Scenario: As a user, I want to start the notebook
    * Given I am on the "root" page
    * When I wait for the "category" grid cell to be visible
    * Then I should see the "item or task" grid cell
  * Tasks
    * start requirements
    * tech stack dependency management: Python only (Node.js optional for dev tooling like ESLint/Prettier)
    * tech stack dependency version constraints
      * Start with latest stable versions
      * Test compatibility in development environment
        ```python
        # Create minimal test notebook
        import ipyreact
        import ipydatagrid
        from ipydatagrid import DataGrid
        import pandas as pd

        # Try to render something
        grid = DataGrid(pd.DataFrame({'test': [1,2,3]}))
        grid  # Does it display?
        ```
      * Pin working versions in requirements.txt
      * Document tested combinations in COMPATIBILITY.md
      * Review quarterly for security updates
    * create and open a notebook
    * populate column headings from: category, item or task, supplier, each, qty, ext, shipping, notes, urgency, importance, sop
    * save this as the default notebook ipynb file
  #### Scenario: As a user, I want to read data from a row
    * Given I can see row 2
    * Then I should see "example" in the "category" column
    * And I should see "cover fence berms with barrier" in the "item or task" column
    * And I should see "have" in the "supplier" column
    * And I should see "0" in the "each" column
    * And I should see "1" in the "qty" column
    * And I should see "1" in the "ext" column
    * And I should see "none" in the "shipping" column
    * And I should see "-" in the "notes" column
    * And I should see "4" in the "urgency" column
    * And I should see "4" in the "importance" column
    * And I should see "new" in the "sop" column
  * Tasks
    * programatically import sample data from /tests/samples.csv
### Feature: Update
  #### Scenario: As a user, I want to update grid cell values
    * Given I am focused on col 1 in row 3
    * When I enter a grid cell value of "test3" for "category"
    * And I enter a grid cell value of "test3" for "item or task"
    * And I enter a grid cell value of "test3" for "supplier"
    * And I enter a grid cell value of "3" for "each"
    * And I enter a grid cell value of "3" for "qty"
    * And I enter a grid cell value of "3" for "ext"
    * And I enter a grid cell value of "test3" for "shipping"
    * And I enter a grid cell value of "test3" for "notes"
    * And I enter a grid cell value of "3" for "urgency"
    * And I enter a grid cell value of "3" for "importance"
    * And I enter a grid cell value of "test3" for "sop"
    * Then the grid cell values should be saved in the notebook
### Feature: Create
  #### Scenario: As a user, I want to create a new row
    * Given I am viewing the data grid
    * Then I should see a blank row at end
    * When I enter a grid cell value for "item or task"
    * Then I should see a new blank row auto created
    * And I should be able to add another row
  * Tasks
    * when data is entered in the last row, create another blank row beneath it
    * when the user presses ctrl-shift-+, add a new row beeneath the current row
### Feature: Delete
  #### Scenario: As a user, I want to delete grid cell contents
    * Given I focus on a grid cell
    * When I use keyboard to delete contents
    * Then the grid cell should be empty
  #### Scenario: As a user, I want to delete a row
    * Given I select a row
    * When I use keyboard to delete row
    * Then the row should be removed
### Feature: Organize
  #### Scenario: As a user, I want to reorder a single row
    * Given I focus on a grid cell in a row
    * When I use keyboard to move row up
    * Then the row should move up one position
    * When I use keyboard to move row down
    * Then the row should move down one position
  #### Scenario: As a user, I want to categorize items hierarchically
    * Given I am editing a row
    * When I enter a grid cell value for "category"
    * And I use keyboard to move down to subcategory
    * And I use keyboard to move down to sub-subcategory
    * Then the item should be nested under sub-subcategory
    * When I use keyboard to move up to subcategory
    * Then the item should be nested under subcategory
    * When I use keyboard to move up to category
    * Then the item should be at the category level
  #### Scenario: As a user, I want to reorder multiple rows
    * Given I focus on a grid cell in a row
    * When I shift select a grid cell above or below
    * Then multiple rows should be selected
    * When I use keyboard to move rows up
    * Then the selected rows should move up together
    * When I use keyboard to move rows down
    * Then the selected rows should move down together
### Feature: Work Offline
### Feature: Visualize
### Feature: Schedule
## Lint tests
  See LINTING.md and ./scripts/lint.sh
  * vale prose linter
    * /.vale.ini
  * jupyter notebook
    * make lint-notebook
  * py
    * v3.x
  * js
    * ecma v6+
  * html
    * v5+
    * validator errors marked as warn, not fail
  * css
    * only rem, at 2 significant digits
    * only hsl, hue at 2 significant digits, saturation and luminance at 1 significant digit
  * gherkin behavioral tests
    * in README.md and other doc; DRY
## Unit tests
  * py
  * js
  * coverage analysis
## Behavioral tests
  * https://pytest-bdd.readthedocs.io/en/stable/
  * Setup
    * Install: `pip install pytest-bdd pytest-splinter`
    * Create `features/` directory for `.feature` files
    * Create `tests/` directory for step definitions
    * Write Gherkin in `.feature` files (one feature per file)
    * Implement step definitions using `@given`, `@when`, `@then` decorators
    * Run: `pytest` (automatically discovers and runs BDD tests)
  * Benefits over nbbdd
    * Uses pytest fixtures directly - no separate test framework
    * **Reuse unit test fixtures in BDD scenarios**
    * Standard pytest plugins work (pytest-splinter for browser testing)
    * Step definitions are just Python functions with decorators
    * Powerful parametrization with Scenario Outlines
  * from user stories in ## Features > User stories > Tasks heirarchy
  * future: coverage analysis
## Notebook cell tests
  * https://github.com/jpmorganchase/nbcelltests
  * Setup
    * Install: `make install` (includes nbcelltests)
    * Build JupyterLab extensions: `make build-lab` (requires node.js, run once after install)
      * Stop JupyterLab first if running (Ctrl+C)
      * Takes a few minutes to compile TypeScript extensions
    * Open JupyterLab: `make notebook`
    * Verify nbcelltests extension is installed:
      * Click the leftmost puzzle piece icon
      * For the warning "The JupyterLab development team is excited to have a robust third-party extension community. However, we do not review third-party extensions, and some extensions may introduce security risks or contain malicious code that runs on your machine. Moreover in order to work, this panel needs to fetch data from web services. Do you agree to activate this feature?" click Yes
      * Review the Installed section to verify that nbcelltests is listed
    * Access nbcelltests UI (Property Inspector):
      * Click the gear icon in the far upper right of the UI, or
      * Use View menu → Show Property Inspector
    * Write tests in cell metadata using Property Inspector
      * Select a cell in the notebook
      * Add test code in the Property Inspector panel
      * Click the save button to save the test to cell metadata
      * Save notebook (Ctrl+S)
      * Stop JupyterLab in terminal (Ctrl+C)
    * Run tests: `make test-notebook`
      * Reads notebook cells and metadata
      * Generates `_notebook_test.py` (unittest file)
      * Executes tests with pytest
      * Each test method includes all previous cells' code for sequential context
    * Lint notebook: `make lint-notebook`
    * To add more tests, restart with `make notebook` and repeat
  * Features
    * Cell-by-cell unit testing with mocks and assertions
    * Tests stored in cell metadata (travels with notebook)
    * Use `%cell` magic to inject cell content into test
    * Lint checks: max lines per cell, max cells, max functions/classes
    * Coverage checking: percentage of cells tested
    * Designed for linearly executed production notebooks
## Device tests
  * mobile
  * tablet - mobile landscape
  * laptop
  * FHD+ screen
  * screen reader
  * seo
  * geo - llmeo
  * feeds
## Security tests
  * static analysis
  * OWASP
  * ISO 27001
  * supply chain dependencies
## To do later
  * ~~before pushing, switch to a feature branch to enable refactoring before main~~
  * ~~IPyReact is React 18 only, are we pinned?  https://github.com/widgetti/ipyreact#which-version-of-react-do-you-use~~
  * compare & contrast storing tests of notebook contents in
    * notebook annotations (& running tests in-notebook? adds noise)
    * python files
    * gherkin step definitions
    * maybe a kind of hybrid or compilation would give both step defs & coverage
  * ahh, nbcelltests depends on testbook?
    * https://www.youtube.com/watch?v=4BFytJoOmOA&t=1319s
    * https://github.com/jpmorganchase/nbcelltests/issues/196
    * need arch diagram of what nbcelltests is doing on top of it
    * plantuml already installed locally?
    * rationale
    * why use one over the other
  * notebooks pytest -v test.py
    * can list the passing test functions?
    * why not when we tried earlier?
  * did you follow this advice in the nbcelltests readme?:  (Note: if using in an environment, you might wish to add --sys-prefix to the serverextension command.)
  * Add cols for subcategory and sub-subcategory
  * Add cols for notes label and value 1, 2, 3
  * Vale config missing** (`.vale.ini`) - Lint script handles gracefully
  * Improve terminology linting with Abstract Syntax Tree (AST) string checking
    * Current grep-based approach in scripts/lint.sh catches double-quoted strings only
    * AST-based checking would catch:
      * Single-quoted strings: `'focus on a cell'`
      * Triple-quoted strings (docstrings): `"""cell documentation"""`
      * f-strings: `f"select {cell}"`
      * Format strings: `"{}".format(cell)`
    * Implementation options:
      * Python: Use `ast` module to parse and check all string literals
      * JavaScript: Use `acorn` or `@babel/parser` to check string literals
      * Or use Semgrep for multi-language AST-based pattern matching
    * See LINTING.md and TERMINOLOGY.md for current implementation
