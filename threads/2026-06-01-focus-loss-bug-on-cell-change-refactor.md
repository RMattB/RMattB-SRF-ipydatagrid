# 2026-06-01 Focus-Loss Bug Fix & grid.on_cell_change Refactor
Context: 40%, 405K/1M — $46.46

---

## Thread

**User:** build context from project

**Dobby LLM:** Full context rebuild — read all source files, notebooks, feature files, step defs, conftest. Summary provided covering architecture, tech stack, data model, shadow/cleared columns, `_user_data`, test structure, known open bugs.

---

**User:** should local LAN be able to see localhost:8000 / 192.168.1.106:8000?

**Dobby LLM:** Yes. `python3 -m http.server` binds `0.0.0.0` by default. `localhost:8000` is machine-only; `192.168.1.106:8000` reaches LAN. Checks: `ss -tlnp | grep 8000`, firewall.

---

**User:** other computer has same error on port 8888

**Dobby LLM:** JupyterLab binds `127.0.0.1` by default. Added `c.ServerApp.ip = "0.0.0.0"` to `jupyter_lab_config.py`.

---

**User:** undo last change, other computer on local LAN has same error

**Dobby LLM:** Reverted. Diagnosis: `ss -tlnp` confirmed JupyterLab bound to `127.0.0.1:8888` only.

---

**User:** bug: moving category value loses focus

**Dobby LLM:** Investigated root cause. Added `refocus` traitlet, `viewport.focus()` in useEffect. Test ran — bug still present (traitlet approach didn't work reliably because IPyReact batches `updating=True/False` so React only sees one render).

**User:** no change. revert changes. make new test step def `Then I should see the grid cell is focused`

**Dobby LLM:** Reverted notebook. Added `check_grid_cell_is_focused` step — first version checked `document.activeElement` inside `.lm-DataGrid-viewport` (DOM focus). Added to `organize_datagrid.feature`.

---

**User:** current test passes but is ok with viewport having focus; active cell may not have focus

**Dobby LLM:** Rewrote step: reads `grid.selections` via JS kernel execute (`window.jupyterapp.serviceManager.sessions`), checks `c1` matches expected column. Asserts selection cursor is at `active_grid_cell["col"]`.

Test correctly fails: `grid.selections is empty or unreadable (got: '[]')` — `window.jupyterapp` unavailable after cells run.

---

**User:** bug test fails (timeout empty selections)

**Dobby LLM:** `window.jupyterapp` confirmed unavailable. Added `selections_json` traitlet + `_write_selections_json()` + `data-selections` DOM attribute (same pattern as `shadow_json`). Test reads `data-selections`. Confirmed `selections_json` populated correctly.

Test now asserts `r1==expected_row and c1==expected_col`. Fails with correct message: `r1=4 c1=2 — lumino cursor drifted`. Bug correctly detected.

---

**User:** found bug only happens on first move before editing; `Then I should see the grid cell is focused` checking first col when it should check second

**Dobby LLM:** Rewrote step: captures `moved_val` via F2 in `alt_shift_right` before key combo; `check_grid_cell_is_focused` opens editor at current col, asserts `current_val == moved_val`. Uses `_click_grid_cell` to regain focus.

Test passes (but click masks bug — confirms focus lost then re-acquired by click).

---

**User:** test logic error — `_click_grid_cell` masks the bug

**Dobby LLM:** Removed `_click_grid_cell` from step. Test now correctly fails with `TimeoutException` — F2 goes nowhere because focus is lost. Bug properly detected.

---

**User:** manual testing confirms bug still exists. test passes — test somehow focuses cell during testing

**Dobby LLM:** Removed `_click_grid_cell`. Test fails (TimeoutException). Root cause: `grid.data = data` in `_on_move` triggers ipydatagrid's `replaceTransforms` → `selectionModel.clear()` → selection and focus lost. `grid.select()` races with the re-render.

Added `time.sleep(0.1)` between `grid.data = data` and `grid.select()` in `_on_move`. Test passes. Ran full suite — 15/15.

---

**User:** uncommented full organize scenario — fails

**Dobby LLM:** Fixed `store_focused_col_row` to clear `moved_val` on each `Given`. Fixed `trigger_cell_changed` sleep to `1.2s`. Fixed `check_row_inherits_value` to poll `data-shadow` for up to 8s.

---

**User:** full test suite — organize test correctly fails (timeout, OS slowing down)

**Dobby LLM:** OS memory/swap issue from accumulated test load. Stopped aggressive polling. Established: `_on_cell_changed` is never being called by `trigger_cell_changed`. Root cause: `editorChanged` flag in MutationObserver never set — Selenium `send_keys` doesn't reliably fire `input` events on lumino's editor. Added document-level `input` capture listener as backup.

---

**User:** continue where left off (Firefox crashed)

**Dobby LLM:** Resumed. Added `force_cellchanged` traitlet + DOM `data-force-trigger` MutationObserver as bypass. Confirmed `forceObserver fired` in JS log and `editorChanged=true` from occluder removal. But `_on_cell_changed` still not running — `data-cellchanged` never changes. Confirmed via file-based debug: `_on_cell_changed` IS running but `_apply_inherited_values` produces wrong shadow because stale `grid.data` from previous cycle is being synced as explicit into `_user_data` (`is_inherited=True` rows getting wrong value from `grid.data`).

Introduced `_last_grid_data` to diff against — if `grid.data[i][col]` unchanged from last assignment, treat as stale inherited (not user-typed). Applied to `is_inherited` branch. Removed all_would_inherit block.

---

**User:** how does this application map to MVC?

**Dobby LLM:** Model = Python kernel (`_user_data`, handlers). View = lumino canvas + IPyReact div. Controller = IPyReact/traitlets bridge (MutationObserver, keydown handler, traitlets, `observe()` callbacks). Key MVC violation: the 0.15s sleep — Model waiting for View to finish writing before Model can read it back.

---

**User:** "the Model has to wait for the View to finish before reading it back" — read what back, from where?

**Dobby LLM:** Clarified: reading the user's new cell value from `grid.data` (Python-side DataFrame). `grid.data` is updated by ipydatagrid receiving the `cell-changed` WebSocket comm message from the browser. `_on_cell_changed` fires (via MutationObserver) at the same moment the message is sent — before Python receives it. The 0.15s sleep is to wait for the comm message to arrive and update `grid.data`. Proposed fix: use `grid.on_cell_change` which receives value directly.

---

**User:** are there other mutation types than edit mode? how is the 0.15s determined?

**Dobby LLM:** Other mutations: Delete, sort, filter (all trigger `grid.data` update); row selection, resize, scroll do not. 0.15s: not measured — was 0.3s originally, reduced to 0.15s during debugging; ~50ms would suffice on localhost. Better fix: `grid.on_cell_change` (no sleep needed).

---

**User:** yes, even if it requires refactoring existing business logic

**Dobby LLM:** Full refactor. Removed: `cellchanged`/`force_cellchanged` traitlets, MutationObserver for editor close, `_on_cell_changed`, `import threading` at module level, `_last_grid_data`. Added: `_on_cell_change(cell)` handler using `grid.on_cell_change`, `_user_data_lock`, `_move_generation` counter, debounced 50ms `threading.Timer`. `_on_cell_change` updates `_user_data` synchronously on kernel thread; background thread does `_apply_inherited_values` + `grid.data = data`. ESM simplified — only `shadow_json` focus-restore useEffect + `handleKeyDown` effect. `trigger_cell_changed` updated.

---

**User:** failures after refactor

**Dobby LLM:** Fixed sequence of races:
1. `set_cell_value_by_index` in `_on_move` fires `on_cell_change` (via `_notify_cell_change`) → added `shift_widget.updating = True` around the swap calls to guard.
2. `_on_cell_change` background thread's `grid.data = data` overwrites move result → `_move_generation` counter: incremented by `_on_move` inside `_user_data_lock`; thread checks inside lock and skips `grid.data = data` if generation changed.
3. Multi-cell Delete spawns many threads → debounced 50ms timer coalesces into one `_run`.
4. Delete test: `grid.data = data` takes time to reach browser; assertion ran before display updated → increased post-Delete sleep from 0.3s → 1.5s in `test_delete_steps.py`.

**Full suite: 15/15 passed.**

---

**User:** was the refactor only for testing, not business logic?

**Dobby LLM:** No — real business logic. Old approach had architectural flaw: app had no direct way to know what was typed; had to sleep + re-read + diff. New `grid.on_cell_change` delivers value directly and synchronously — correct and reliable for actual users, not just tests.

---

**User:** document bugfix and refactoring under README.md line 326

**Dobby LLM:** Added to README.md under open bugs: struck through "bug: moving category value loses focus" with full root cause + fix notes. Added "Refactor: replaced `cellchanged` traitlet + MutationObserver + 0.15s sleep with `grid.on_cell_change`" with 6 bullet points covering implementation details.

---

**User:** does sequence diagram at README.md:278 need update?

**Dobby LLM:** Yes — fully rewrote diagram and "Why each layer matters" to reflect `grid.on_cell_change` architecture: direct value delivery, synchronous `_user_data` update, debounced background thread, `_user_data_lock`, `_move_generation` counter.

---

**User:** explain useEffect in this application / explain useEffect in the stack

**Dobby LLM:** Three effects in `ShiftCellWidget`: (1) `updatingRef` sync — keeps mutable ref current so static `handleKeyDown` closure sees latest `updating` without re-registering; (2) `shadow_json` focus restore — calls `viewport.focus()` after every Python `grid.data = data` write (guarded: no-op if editor open); (3) `handleKeyDown` — registers `Alt+Shift+Arrow` listener once on mount, returns cleanup. useEffect is the escape hatch from React's declarative tree into lumino's imperative DOM. Stack position: View layer, boundary between React (component tree) and lumino (canvas/events).

---

**User:** update thread log

**Dobby LLM:** Created this file.
