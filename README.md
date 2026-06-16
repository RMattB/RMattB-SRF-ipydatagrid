# Augmented Jupyter ipydatagrid with React
  * This markdown rendered: /nice-md-outline-renderer.html
## Demo videos
  Lengths: [1 minute](demo-video-1-minute.mp4), [5 minutes](demo-video-5-minutes.mp4), [10 minutes](demo-video-10-minutes.mp4)
  * Farm information management systems have great potential, but putting data in can be a big chore
  * [Goals](#goals)
  * [Benefits](#benefits)
  * So I built a prototype of the user interface I always wanted
  * [Nice to have requirements](#nice-to-have-requirements)
  * [Features > User stories > Tasks hierarchy](#features-user-stories-tasks-hierarchy) are executable specifications
    * This hierarchy forms one big outline
    * Some of these specs are executable behavioral test code in the Gherkin language (declarative specifications), directly from this readme
    * Some of these specs were executed by the LLM coding assistant, directly from this readme
  * | LLM coding assistant, custom 3-level memory: | 1. <br /> Claude auto-memory | **2. <br /> LLM-generated custom "thread logs"** <br /> (unique to this project?) | 3. <br /> Raw threads saved |
    |---|---|---|---|
    | Keeps every prompt | no | **yes** | yes |
    | Continuous sharing, learning, & improvement for engineers | no | **yes** | yes |
    | Context reload cost | very cheap | **cheap** | expensive |
    | Context reload depth | low | **medium & adequate** | high |
    | Stored (for this project) | organized into this readme, <br />for everyone | **committed in <br />/threads/** | committed in <br />/threads/raw/ |
  * Live demo of the prototype UI, a front end to a farm management system like FarmOS
    * categorization, like an outline
    * fundamental unit of information is an "item or task"
    * cost planning
    * prioritization/triage matrix
    * other metadata
## LLM Agent Instructions (always do)
  * Read ~/.claude/agents.md at thread start. Do not copy its contents here or to this project's /.claude/agents.md
## Goals
  1. ease the farm data input bottleneck for farm business owners
  1. use familiar spreadsheet ux features to speed data creation
  1. augment ux with features from other application paradigms to organize data
      * outliners - nested lists
        * auto-fill grouping, avoiding repetition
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
        * progress tracking - kanban
        * definition of done - verification - validation
        * following up - dependencies - next action - order - sequencing
      * visualizations
## Benefits
  * documentation & traceability of value added practices, justifying premium pricing
  * save time which can be invested into health of farm and farmers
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
    * scientific research visualizations (for free from Jupyter)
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
## Features > User stories > Tasks hierarchy
### Feature: Read
  #### Scenario: As a business owner, I want to start the notebook
    * Given I am on the "root" page
    * When I wait for the "category" grid cell to be visible
    * Then I should see the "item or task" grid cell
  * Tasks
    * ~~start requirements~~
    * ~~tech stack dependency management: Python only (Node.js optional for dev tooling like ESLint/Prettier)~~
    * ~~create and open a notebook~~
    * ~~populate column headings from: category, item or task, supplier, each, qty, ext, shipping, notes, urgency, importance, how/sop~~
    * ~~save this as the default notebook ipynb file~~
  #### Scenario: As a business owner, I want to read data from a row
    * Given I can see row 2
    * Then I should see "chicken meat" in the "category" column
    * And I should see "flat brooder heater" in the "item or task" column
    * And I should see "Strombergs" in the "supplier" column
    * And I should see "50" in the "each" column
    * And I should see "1" in the "qty" column
    * And I should see "50" in the "extended" column
    * And I should see ">$150" in the "shipping" column
    * And I should see "3" in the "urgency" column
    * And I should see "2" in the "importance" column
    * And I should see "chick care protocol" in the "how/sop" column
  * Tasks
    * ~~programatically import sample data from /tests/samples.csv~~
### Feature: Update
  #### Scenario: As a business owner, I want to update grid cell values
    * Given I am focused on col 1 in row 3
    * When I enter a grid cell value of "test-edit03" for "category"
    * Then I should see a grid cell value of "test-edit03" for "category"
    * And I enter a grid cell value of "test3" for "supplier"
    * And I enter a grid cell value of "test-edit03" for "subcategory"
    * And I enter a grid cell value of "test-edit03" for "sub-subcategory"
    * And I enter a grid cell value of "test-edit03" for "item or task"
    * And I enter a grid cell value of "test-edit03" for "supplier"
    * And I enter a grid cell value of "3" for "each"
    * And I enter a grid cell value of "3" for "qty"
    * And I enter a grid cell value of "3" for "extended"
    * And I enter a grid cell value of "test-edit03" for "shipping"
    * And I enter a grid cell value of "test-edit03" for "notes"
    * And I enter a grid cell value of "3" for "urgency"
    * And I enter a grid cell value of "3" for "importance"
    * And I enter a grid cell value of "test-edit03" for "how/sop"
    * And I save the notebook
    * Then the grid cell values should be saved in the notebook
  * Tasks
    * ~~change values of row 3, save notebook, verify changes~~
### Feature: Create
  #### Scenario: As a business owner, I want to create a new row
    * Given I am viewing the data grid
    * Then I should see a blank row at end
    * When I enter a grid cell value for "item or task"
    * Then I should see a new blank row auto created
    * And I should be able to add another row
  * Tasks
    * ~~doc keyboard grid cursor nav~~
      * ~~https://github.com/jupyter-widgets/ipydatagrid/blob/main/examples/CellEditing.ipynb~~
        * ~~Down: Enter~~
          * ~~does nothing in current jupyterlab ipydatagrid~~
        * ~~Up: Shift + Enter~~
          * ~~does nothing in currenty jupyterlab ipydatagrid~~
          * ~~adds a new **notebook** cell (after the notebook cell containing ipydatagrid)~~
        * ~~Right: Tab~~
          * ~~does nothing in currenty jupyterlab ipydatagrid~~
        * ~~Left: Shift + Tab~~
          * ~~does nothing in currenty jupyterlab ipydatagrid~~
        * ~~enter and tab are bound in .venv/share/jupyter/lab/staging/node_modules/@lumino/datagrid/src/basickeyhandler.ts (move down/right)
          but intercepted by jupyterlab notebook widget and completer handlers
          before reaching the grid - so they do nothing for grid cursor nav~~
          * ~~the lumino implementation is valid MVP; the CellEditing.ipynb docs
            may be correct for classic jupyter notebook, which has a simpler
            event handler chain - but are wrong for this jupyterlab context~~
          * ~~hyphen, underscore~~
            * ~~does nothing in currenty jupyterlab ipydatagrid~~
      * actual grid cursor nav keys
        * move focus left: left arrow
        * move focus right: right arrow
        * move focus up: up arrow, page up
        * move focus down: down arrow, page down
        * move focus with arrow to edge of grid: ctrl plus arrow
      * other keys actual behavior
        * leave editing of grid cell: esc
        * unfocus/blur & home grid cursor position: esc
          * confirmed: after double esc, arrow key navigation originates from first grid cell (top-left)
        * delete grid cell value: del
        * copy grid cell value: ctrl+c
          * custom handler required: data lives on canvas, not in html dom
          * lumino extracts from DataModel and writes to clipboard
        * paste grid cell value: ctrl+v
          * no custom handler needed: pastes natively into the `<input>` editor
          * works outside edit mode too: ctrl+v keyCode 86 = 'V' accidentally
            matches /[a-zA-Z0-9-_ ]/, opening the editor via the same regex
            side effect as f2; browser then immediately pastes into the
            newly focused, all-selected `<input>`
        * extend grid cell selection: shift + move focus
        * grid cell edit mode and select all text
          * space: grid cell edit mode & select all (confirmed)
          * function keys
            * all f1-f11 keyCodes map to letters matching the regex, but browser intercepts most
            * f1: captured by firefox (help)
            * f2: grid cell edit mode & select all (confirmed via debugger)
              * accidental feature: f2 keyCode 113 = 'q' via String.fromCharCode, matches /[a-zA-Z0-9-_ ]/ in lumino keydown handler
            * f3: captured by firefox (find)
            * f4: grid cell edit mode & select all (confirmed)
            * f5: captured by firefox (reload)
            * f6: captured by firefox (address bar focus)
            * f7: captured by firefox (caret browsing)
            * f8: grid cell edit mode & select all (confirmed)
            * f9: grid cell edit mode & select all (confirmed)
            * f10: captured by firefox (drop down menu)
            * f11: captured by firefox (fullscreen)
            * f12: no match (keyCode 123 = '{', fails regex)
          * ctrl plus non-special letter
            * via String.fromCharCode, matches /[a-zA-Z0-9-_ ]/
            * ctrl+a: accidental feature of edit & select all, any non-special letter does that
            * ctrl+b: captured by notebook ui (show/hide file browser sidebar)
            * ctrl+d: captured by firefox (bookmark)
            * ctrl+e: grid cell edit mode & select all (confirmed)
            * ctrl+f: captured by notebook ui (find within notebook cells, not grid cells)
            * ctrl+g: grid cell edit mode & select all (confirmed)
            * ctrl+h through ctrl+z: untested - likely mix of browser/notebook/grid captures
          * any letter or digit
            * existing text all pre-selected via input.select() - typed character immediately replaces it
            * same accidental feature mechanism as f2 and ctrl plus non-special letter
      * modifier key platform differences
        * per .venv/share/jupyter/lab/staging/node_modules/@lumino/domutils/src/platform.ts
        * lumino uses Platform.accelKey(event) for the "jump to edge" and copy shortcuts
          * mac: cmd key (event.metaKey)
          * linux, windows: ctrl key (event.ctrlKey)
        * shift key (event.shiftKey) - same on all platforms
        * therefore (@lumino/datagrid/src/basickeyhandler.ts):
          * move focus to edge of grid: ctrl+arrow (linux/windows), cmd+arrow (mac)
          * extend selection to edge: ctrl+shift+arrow (linux/windows), cmd+shift+arrow (mac)
          * copy grid cell value: ctrl+c (linux/windows), cmd-c (mac)
          * page up/down with accel key: ignored by lumino (Platform.accelKey check returns early)
      * ui planning note: any unintercepted ctrl+letter or f-key (f1-f11) will
        accidentally trigger grid cell edit mode & select all via lumino's regex side effect.
        custom keyboard shortcuts for features (Create, Delete, Organize etc.)
        must either: avoid these keys, intercept them before lumino's keydown
        handler, or override ipydatagrid's KeyHandler to use event.key instead
        of String.fromCharCode(event.keyCode)
    * ~~what keys add a grid row by default?~~
      * ~~none~~
      * ~~add empty rows in the very beginning~~
      * ~~later~~
        * ~~monitor to see if running out of empty rows, and add in batches of 10, due to delay~~
        * ~~when data is entered in the last grid row, create another blank row beneath it~~
        * ~~when the user presses ??, add a new grid row beneath the current row~~
    * ~~test typing in the first blank row~~
### Feature: Delete
  #### Scenario: As a business owner, I want to delete grid cell contents
    * Given I focus on a grid cell
    * When I use keyboard to delete contents
    * Then the grid cell value should be empty
  * Tasks
    * ~~test single grid cell deletion~~
  #### Scenario: As a business owner, I want to delete grid cell values of a row
    * Given I select a row
    * When I use keyboard to delete row grid cell values
    * Then the row grid cell values should be empty
  * Tasks
    * ~~test row cells deletion~~
### Feature: Organize
  #### Scenario: As a business owner, I want to categorize items hierarchically
    * Given I am focused on col 1 in row 5
    * When I enter a grid cell value of "test-cat05" for "category"
    * Then I should see a grid cell value of "test-cat05" for "category"
    * When I use keyboard Alt+Shift+Right to move the value right
    * Then I should see a grid cell value of "test-cat05" for "subcategory"
    * When I use keyboard Alt+Shift+Right to move the value right
    * Then I should see a grid cell value of "test-cat05" for "sub-subcategory"
    * When I use keyboard Alt+Shift+Left to move the value left
    * Then I should see a grid cell value of "test-cat05" for "subcategory"
    * When I use keyboard Alt+Shift+Left to move the value left
    * Then I should see a grid cell value of "test-cat05" for "category"
    * Given I am focused on col 1 in row 6
    * Then I should see a grid cell value of "test-cat05" for "category"
  * Tasks
    * ~~basic keyboard move of grid cell value left and right~~
    * ~~constrain moves among only category, subcategory, sub-subcategory~~
    * ~~if row has a value for col:[item or task], and col:[category, subcategory, or sub-subcategory] are empty, then copy the previous row's values, displayed in light text~~
      * ~~aka: row header category hierarchy which shadow-inherits & fills-down~~
      * ~~aka: hierarchical row headers with shadow fill-down~~
      * ~~inherit on initial load~~
      * ~~auto-update inherited values when category or item columns change~~
        * ~~Chunk 1 — Reliable trigger~~
          * ~~(IPyReact): add a `cell_changed` traitlet to `ShiftCellWidget`; JS listens for the grid cell editor closing and sets it — Python observes it instead of `on_cell_change~~
        * ~~Chunk 2 — Lightweight shadow-only update~~
          * ~~Instead of re-running `_apply_inherited_values` on the full DataFrame and writing all values back, only update shadow columns for the affected row and rows below it~~
          * ~~Avoids the O(n²) `set_cell_value_by_index` storm that likely caused the runaway kernel~~
          * ~~Depends on: Chunk 1 confirming the trigger works~~
        * ~~Chunk 3 — Re-entrancy guard~~
          * ~~Add `_updating_inherited` flag as a module-level bool~~
          * ~~Wrap the handler body in `if _updating_inherited: return` / `try/finally`~~
          * ~~Small, isolated, testable independently~~
          * ~~Depends on: Chunk 2~~
        * ~~Chunk 4 — numpy bool cast~~
          * ~~Ensure all shadow column writes use `bool(...)` not `numpy.bool_`~~
          * ~~Can be applied as a one-liner fix to Chunk 2's write path~~
          * ~~Depends on: Chunk 2~~
          * ~~inherited rows update automatically~~
        * ~~Chunk 4.1 - fix resulting ui bugs~~
          * ~~edits to any col:"item or task" grid cell are lost~~
          * ~~after editing ordinary grid cell, focus is lost~~
          * ~~values entered in grid cells which were previously inheriting do not save~~
          * ~~moved category values not marked explicit (black, rather than inherited, grey)~~
        * ~~Chunk 4.5 - handle manual category entry after inheritance~~
        * ~~Chunk 5 — Alt+Shift+Arrow integration~~
          * ~~Call the handler explicitly from `_on_move` after the swap~~
          * ~~Depends on: Chunks 2, 3, 4 all passing~~
        * ~~Chunk 6 — Regression test~~
          * ~~Add a Gherkin scenario + step def: edit a hierarchy grid cell, verify adjacent rows update their inherited display~~
        * ~~bug: moving category value loses focus~~
          * ~~Root cause: `grid.data = data` in `_on_move` called `replaceTransforms` in ipydatagrid's JS, which cleared lumino's `selectionModel` and dropped DOM focus~~
          * ~~Fix: removed `grid.data = data` from `_on_move`; swaps now use `set_cell_value_by_index` only; focus restored via `shadow_json` useEffect calling `viewport.focus()` after every shadow write~~
          * ~~`_user_data` shadow columns updated in `_on_move` via `_apply_inherited_values` on a copy, without reassigning `grid.data`~~
          * ~~Refactor: replaced `cellchanged` traitlet + MutationObserver + 0.15s sleep with `grid.on_cell_change`~~
            * ~~Old approach: MutationObserver detected editor close → set `cellchanged` traitlet → background thread slept 0.15s → re-read `grid.data` to find what changed — fragile, racy~~
            * ~~New approach: `grid.on_cell_change(_on_cell_change)` receives the edited cell's value directly and synchronously; no sleep, no re-read~~
            * ~~`_user_data` updated synchronously on kernel thread; background thread only does `_apply_inherited_values` + `grid.data = data`~~
            * ~~`_user_data_lock` + `_move_generation` counter prevent races between `_on_cell_change` background thread and `_on_move` kernel thread~~
            * ~~Debounced 50ms timer coalesces rapid `on_cell_change` calls (e.g. multi-cell Delete) into one recomputation~~
            * ~~`set_cell_value_by_index` in `_on_move` guarded with `shift_widget.updating = True` to prevent spurious `on_cell_change` from programmatic writes~~
  #### Scenario: As a business owner, I want to reorder a single row
    * Given I am focused on col 1 in row 2
    * When I press Shift+Alt+Up to move row up
    * Then the row should move up one position
    * When I press Shift+Alt+Down to move row down
    * Then the row should move down one position
  * Tasks
    * ~~handle focus in first col~~
    * ~~handle focus any any col~~
    * ~~handle reaching top limit~~
    * ~~handle reaching bottom limit~~
    * ~~preserve/restore focus after move~~
### Feature: Usability
  #### Scenario: As a business owner, I want to see when any grid cell value in the row was last modified
    * Given I am focused on col 1 in row 2
    * When I enter a grid cell value of "test-mod02" for "category"
    * Then I should see a grid cell value of "test-mod02" for "category"
    * And I should see a time and date within 2 minute ago in "modified"
  * Tasks
    * ~~add modified col to test data, last col~~
    * ~~make modified col non-writable / read only for user~~
    * ~~when any grid cell is edited, update it's row's modifed col~~
  #### Scenario: As a business owner, I want indications of related columns
    * ~~Skipping BDD tests for static styling~~
  * Tasks
    * ~~category: font size 115% of default~~
    * ~~subcategory: font size 110% of default~~
    * ~~sub-subcategory: font size 105% of default~~
    * ~~category, subcategory, sub-subcategory: very light grey background~~
    * ~~category, subcategory, sub-subcategory: increase col widths to show name~~
    * ~~item or task: increase col width to show name~~
    * ~~item or task: very light yellow background~~
    * ~~each, qty, ext: decrease col width 50% of default~~
    * ~~each, qty, ext: very light blue background~~
    * ~~urgency, importance: very light green background~~
    * ~~modified: very light grey background~~
  #### Scenario: As a business owner, I want faster row move
  #### Scenario: As a business owner, I want faster copy & paste
  #### Scenario: As a business owner, I want to undo my last changes
  #### Scenario: As a business owner, I want to move explicit category from any grid cell in the row
  #### Scenario: As a business owner, I want enhanced ui for custom notes grid cells
  #### Scenario: As a business owner, I want to reorder multiple rows
    * Given I focus on a grid cell in a row
    * When I shift select a grid cell above or below
    * Then multiple rows should be selected
    * When I use keyboard to move rows up
    * Then the selected rows should move up together
    * When I use keyboard to move rows down
    * Then the selected rows should move down together
  * Tasks
    * handle focus in first col
    * handle focus any any col
    * handle reaching top limit
    * handle reaching bottom limit
  #### Scenario: As a business owner, I want to collapse & expand multiple rows
### Feature: Visualize
### Feature: Schedule
### Feature: Work Offline
### Feature: Assignment
### Feature: Location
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
  * yaml
    * yamllint validates .gitlab-ci.yml syntax locally before commit
## Unit tests
  * py
  * js
  * coverage analysis
## Behavioral tests
  * Note: on older hardware, the waits & sleeps in the tests may not wait long enough for operations to finish.  One help is to close all browser windows, so that Selenium's is the only one.
  * Note: grid cell keyboard navigation uses nav_to_grid_cell() (JS viewport.focus() + Ctrl+Left/Up anchor + arrow keys) rather than pixel-based clicks, so tests are immune to column-width changes.  If F2 intermittently fails to open the editor, the likely cause is viewport focus being dropped by a concurrent grid.data reassignment or Escape-after-edit; nav_to_grid_cell() and the per-F2 viewport.focus() re-assert in the delete loop guard against this.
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
  * from user stories in ## Features > User stories > Tasks hierarchy
  * future: coverage analysis
  * canvas testing options 
    * grid cell position computation ( _open_grid_cell_editor() )
    * row header click investigation (select_row() in test_delete_steps.py)
      * confirmed correct coordinates: lx=29, ly=76 for row 3 header centre
      * move_to_element_with_offset(viewport, cx, cy) verified to land at lx=29, ly=76
      * JS mousedown/mouseup/click dispatch also tried at correct clientX/Y
      * row is NOT selected by any method despite correct coordinates
      * root cause unknown - selenium click events may not satisfy lumino's
        mousedown handler requirements for row header selection
      * workaround: keyboard-navigate to first data grid cell in row via nav_to_grid_cell(), then Ctrl+Shift+Right to select full row
      * when focusing on any grid cell in a row, the row header changes color.  there is no separate row header indication acknowledging full row selection.
    * value testing (ex: grid cell edit & copy)
    * selenium 4 basic features
      * elem.save_screenshot(dest_image_file_path)
      * expect(File.exists?(dest_image_file_path)).to be true
      * puts FastImage.type(dest_image_file_path) # => "png"
      * image_dimensions = IO.read(dest_image_file_path)[0x10..0x18].unpack('NN')
    * screenshot comparison (BackstopJS-like Playwright + Galata)
      * Playwright + Galata is a better fit than BackstopJS for this project
        * JupyterLab-native API: `page.notebook.runCellByCell()`, `page.theme.setTheme()`, etc. replace fragile Run menu clicking and sleep-based timing in conftest.py
        * visual regression: pixel-diff (via `pixelmatch`) catches unintended rendering changes to column widths, fill-down grey text, background colours
        * headed mode + `slowMo` + `--ui` timeline improves on current sleep-based Selenium debugging
        * ipydatagrid itself uses Playwright + Galata in its own test suite
        * canvas limit: Playwright cannot inspect individual grid cell values inside the `<canvas>` — same limitation as Selenium; in all tools, grid cell value checking relies on opening edit mode (F2) to expose the `<input>` element in the DOM
          * workarounds would carry over unchanged: `nav_to_grid_cell` + F2 to read editor input, `#shift-grid-cell-widget[data-filldown]` as DOM state bridge, `export_grid_state` via kernel
          * `data-filldown` bridge is cleaner in Playwright: `page.locator('#shift-grid-cell-widget').getAttribute('data-filldown')` vs current `browser.execute_script(...)`
        * migration cost: all step defs would need rewriting in TypeScript; option to run both in parallel (Selenium for BDD scenarios, Playwright for visual regression)
    * border identification (ex: grid cell, chart, ..)
    * costly llm image inspection
    * costly human image inspection
    * other systems, costly?
      * https://unogeeks.com/selenium-canvas-testing/
      * Cypress
      * Puppeteer
      * Konva.js
## Notebook tests
  * https://github.com/nteract/testbook
  * Tests live in `tests/test_notebook.py`, not in notebook metadata
  * Setup
    * Install: `make install` (includes testbook)
  * Run: `make test-notebook`
  * Features
    * Standard pytest file - no notebook metadata noise
    * Uses `tb.value("expression")` to evaluate expressions in the notebook kernel
    * Executes notebook cells, then asserts against kernel state
    * Reuses pytest fixtures alongside BDD step definitions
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
  * https://gitlab.com/explore/catalog
## Non-critical path / non-functional do later
  * ~~before pushing, switch to a feature branch to enable refactoring before main~~
  * ~~IPyReact is React 18 only, are we pinned?  https://github.com/widgetti/ipyreact#which-version-of-react-do-you-use~~
  * ~~compare & contrast storing tests of notebook contents in~~
    * ~~notebook annotations (& running tests in-notebook? adds noise)~~
    * ~~**python files** - best for this case~~
    * ~~gherkin step definitions~~
    * ~~?maybe a kind of hybrid or compilation would give both step defs & coverage?~~
  * ~~nbcelltests depends on testbook? no, just proposed~~
    * ~~https://www.youtube.com/watch?v=4BFytJoOmOA&t=1319s~~
    * ~~https://github.com/jpmorganchase/nbcelltests/issues/196~~
    * ~~need arch diagram of what nbcelltests is doing on top of it~~
    * ~~plantuml already installed locally?~~
    * ~~rationale~~
    * ~~why use one over the other~~
  * ~~switch from nbcelltests to testbook, since we don't need the tests to be in the notebook itself~~
    * ~~done: testbook 0.4.2, tests/test_notebook.py, 5 tests passing~~
  * ~~did you follow this advice in the nbcelltests readme?:  (Note: if using in an environment, you might wish to add --sys-prefix to the serverextension command.)~~
  * ~~notebooks pytest -v test.py~~
    * ~~can list the passing test functions?~~
    * ~~why not when we tried earlier?~~
    * ~~it's default now - yay~~
  * ~~make test fail not matching data~~
    * ~~non-matching data fails yay~~
  * ~~add cols for subcategory and sub-subcategory~~
  * ~~add cols for notes label and value 1, 2, 3~~
  * ~~investigate double notebook grid cell edit~~
  * ~~clarify def active_cell():~~
  * ~~disambiguate "cell" in tests~~
  * ~~change column pixel guessing to keyboard nav for much faster testing, and datagrid autoscroll support~~
  * ~~make notebook test window shorter, 800~~
  * ~~show modifier & arrow keys' active keydowns with cursor~~
  * ~~ensure that all threads file names are prefixed with sortable date~~
  * ~~test doc of mvc classes, inside venn diagram of stack layers, as 2 separate svg renderings: 1: plantuml and 2: mermaid graph TD~~
    * plantuml
      ![MVC stack PlantUML](threads/2026-06-02%20mvc-stack-plantuml.svg)
    * mermaid
      ```mermaid
        graph TD
          subgraph Browser["Browser / JupyterLab"]
              subgraph React["React Layer (IPyReact)"]
                  V["View\nShiftCellWidget\n_esm JSX\nkeydown handler\nuseEffect / viewport.focus()"]
              end
              subgraph Lumino["Lumino / ipydatagrid"]
                  W["Widget\nDataGrid canvas\nlm-DataGrid-viewport\ncellEditorInput"]
              end
          end
          subgraph Kernel["Python Kernel"]
              subgraph Model["Model Layer"]
                  UD["_user_data\nDataFrame\nsource of truth\nexplicit values only"]
                  SC["Filldown flag cols\n_*_filled\n_*_cleared\nbooleans"]
                  GD["grid.data\nDataFrame\ndisplay model\nfilled by _apply_filldown"]
              end
              subgraph Controller["Controller Layer"]
                  OM["_on_move\nAlt+Shift+Arrow\nswaps cols\nupdates _user_data\nincrements _move_generation"]
                  OC["_on_cell_change\ngrid.on_cell_change\nupdates _user_data\ndebounces 50ms thread"]
                  AIV["_apply_filldown\nfill-down hierarchy\nmutates data copy"]
                  WSJ["_write_filldown_json\nencodes filldown state\nto shift_widget.filldown_json DOM"]
              end
              subgraph Sync["Traitlet Sync\nIPyReact bridge"]
                  T1["move traitlet\nJS sets right|ts\nPython observes"]
                  T2["updating traitlet\nre-entrancy guard\nprogrammatic writes"]
                  T3["filldown_json traitlet\nDOM data-filldown attr\ntest inspection"]
              end
          end
          subgraph CSV["Persistent Storage"]
              F["tests/samples.csv\n18 user cols\n+ filldown flag cols at runtime"]
          end
      
          V -- "setMove(direction|ts)" --> T1
          T1 --> OM
          OM -- "set_cell_value_by_index" --> W
          OM -- "grid.select()" --> W
          W -- "on_cell_change fires" --> OC
          OC -- "debounced Timer 50ms" --> AIV
          AIV --> GD
          GD -- "grid.data = data\nWebSocket comm" --> W
          OM --> WSJ
          OC --> WSJ
          WSJ --> T3
          T3 -- "data-filldown attr" --> V
          T2 -- "blocks OC during\nprogrammatic write" --> OC
          UD -- "copy for recompute" --> AIV
          OM -- "write explicit values" --> UD
          OC -- "write explicit values" --> UD
          F -- "pd.read_csv\non notebook load" --> UD
      ```
  * ~~"shadow" has 2 uses, oops - renamed to filldown~~
  * ~~should test-bdd include a notebook clean at the beginning? already is.~~
  * ~~rationale col, other cols use w words?~~
    * ~~what = item or task~~
    * ~~how/sop - rename~~
    * ~~why/rationale - add~~
    * ~~when - see ### Feature: Schedule~~
    * ~~who - future user integration - see ### Feature: Assignment~~
    * ~~where - future location integration - see ### Feature: Location~~
  * ~~save /threads/raw/, dated, without pii~~
  * ~~rename ext col to extended~~
  * ~~fix tests for col placement independence, support gherkin @ignore~~
  * ~~relatable demo sample-test content~~
  * ~~demo videos (OBS Studio)~~
  * ~~lint~~
    * ~~lint ignore long lines, .venv & threads~~
    * ~~rename ambiguous shift-cell-widget to shift-grid-cell-widget,thanks to Vale prose linter~~
    * ~~rename ambiguous "Jupyter cell"~~
    * ~~fix lint Flake8 (Python)~~
    * ~~update vale lint config~~
    * ~~rename ambiguous: cell changed~~ Linting Summary: ✓ All checks passed!
  * ~~prep for gitlab~~
    * ~~LICENSE file — none for now, but don't merge outside contributions until chosen.~~
    * ~~Check `.gitignore` covers `.venv/`, `__pycache__/`, `*.pyc`, `.pytest_cache/` — standard Python noise~~
    * ~~Add a `requirements.txt` — the `make install` command pip-installs packages directly; a pinned requirements file makes it reproducible for others~~
    * ~~`README.md` mentions GitLab CI but there's no `.gitlab-ci.yml` yet — at minimum a lint job~~
  * ~~doc keys in notebook markdown cell immediately below datagrid:~~
    * ### Editing the grid cells
      * The Shift key normally shifts into uppercase.  The **Alt**ernate things Shift does here with the **Alt** key are:
      | Action | Keys |
      |---|---|
      | Shift a category Left or Right | Shift+Alt+Left Arrow, Shift+Alt+Right Arrow |
      | Shift an entire row Up or Down | Shift+Alt+Up Arrow, Shift+Alt+Down Arrow |
      | Copy | Ctrl/Cmd + C |
      | Paste | Ctrl/Cmd + V |
      | Edit | type any letter, number, F2, or double-click |
      | Leave Edit, Deselect | Esc |
      | Delete grid cell value | Del, Backspace |
  * ~~tag first prototype pre-alpha release v0.1.0~~
  * ~~publish on gitlab~~
    ```
    * group https://gitlab.com/rmattb-group-srf
    * project https://gitlab.com/rmattb-group-srf/rmattb-srf-ipydatagrid
    * keys https://docs.gitlab.com/user/ssh/#generate-an-ssh-key-pair
      * git remote show origin
      * fatal: 'origin' does not appear to be a git repository
    * push https://gitlab.com/rmattb-group-srf/rmattb-srf-ipydatagrid#:~:text=Push%20an%20existing%20Git%20repository
      * git remote add origin git@gitlab.com:rmattb-group-srf/rmattb-srf-ipydatagrid.git
      * git push --set-upstream origin --all
      * git push --set-upstream origin --tags
      * git remote show origin
        * remote origin
          Fetch URL: git@gitlab.com:rmattb-group-srf/rmattb-srf-ipydatagrid.git
          Push  URL: git@gitlab.com:rmattb-group-srf/rmattb-srf-ipydatagrid.git
          HEAD branch: spike00
          Remote branches:
            spike00 tracked
            spike01 tracked
            spike02 tracked
    ```
    * move to dedicated group https://gitlab.com/rmattb-group-jupyter/rmattb-srf-ipydatagrid
                              https://gitlab.com/rmattb-group-jupyter/rmattb-srf-ipydatagrid.git
    * readme rendered https://gitlab.com/rmattb-group-jupyter/rmattb-srf-ipydatagrid#augmented-jupyter-ipydatagrid-with-react
    * https://gitlab.com/rmattb-group-jupyter/rmattb-srf-ipydatagrid#augmented-jupyter-ipydatagrid-with-react
    * permalink https://gitlab.com/rmattb-group-jupyter/rmattb-srf-ipydatagrid/-/tree/6c3d9e6868352848b839120da534df29b40a599c/#augmented-jupyter-ipydatagrid-with-react
  * ~~fix gitlab build~~
    * ~~Fix .gitlab-ci.yml indentation and use rules instead of only~~
    * ~~add lint to check this, separate commit~~
    * ~~Allow manual pipeline triggers and use default branch variable~~
    * ~~Pipeline #2605408977 passed~~
  * gitlab -> github direct import? rmattb
  * github links readme
  * spike03 branch
  * delete copy /clean-pii-keep-names-example--git-filter-repo.sh
  * karpathy-inspired agents add?
  * check/auto-lint notebook
  * pre-commmit hook lint
  * linger selenium cursor metadata visibly
  * some shell exceptions
  * profile row move
  * add unit tests to gitlab ci
  * add selenium tests to gitlab ci
  * add selenium failed test screenshots to gitlab ci
  * improve tests' content independence
  * move down incorrect focus
  * move explicit category from anywhere in the row
  * "lumino moves the cursor down one row on Escape-after-edit" - CND
  * file zed bug for gherkin *.feature Toggle Line Comment
  * doc local test config with jupyter_lab_config.py
  * vale config missing** (`.vale.ini`) - Lint script handles gracefully
  * doc stack layers' key capture with a table of layers vs keys
  * monitor to see if running out of empty rows, and add in batches of 10, due to delay
  * check for / use more built-in or library step definitions
  * factor out shared bdd test step definitions like store_focused_col_row()
  * speed up delete tests with poll for the filldown_json to update (same pattern as `check_row_inherits_value`) rather than sleeping a fixed amount
  * improve terminology linting with Abstract Syntax Tree (AST) string checking
    * Current grep-based approach in scripts/lint.sh catches double-quoted strings only
    * AST-based checking would catch:
      * Single-quoted strings: `'focus on a grid cell'`
      * Triple-quoted strings (docstrings): `"""grid cell documentation"""`
      * f-strings: `f"select {grid-cell}"`
      * Format strings: `"{}".format(grid-cell)`
    * Implementation options:
      * Python: Use `ast` module to parse and check all string literals
      * JavaScript: Use `acorn` or `@babel/parser` to check string literals
      * Or use Semgrep for multi-language AST-based pattern matching
    * See LINTING.md and TERMINOLOGY.md for current implementation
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
    * Document tested combinations in COMPATIBILITY.md
    * Review quarterly for security updates
  * pyproject.toml before distribution
