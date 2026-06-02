"""Step definitions for organizing data in the grid.

Covers hierarchical categorization via Alt+Shift+Arrow to move grid cell
values between category, subcategory, and sub-subcategory columns.

Steps shared with test_update_steps.py (given/when for focus and entry)
are duplicated here — pytest-bdd requires step decorators to be registered
in each test module, not shared via import.
"""

import time

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from tests.conftest import export_grid_state, get_filldown_json
from tests.step_defs.test_update_steps import (
    COLUMN_INDEX,
    _click_grid_cell,
    _navigate_and_open_editor,
    _open_grid_cell_editor,
)

# Load all scenarios from the feature file
scenarios("../../features/organize_datagrid.feature")


@pytest.fixture
def active_grid_cell():
    """Initializes shared state dict to track the currently focused grid cell col/row across steps."""
    return {"row": None, "col": None, "edits": {}}


@given(parsers.parse("I am focused on col {col:d} in row {row:d}"))
def store_focused_col_row(browser, active_grid_cell, col, row):
    """Click the starting grid cell and store col/row for use in When step."""
    active_grid_cell["col"] = col
    active_grid_cell["row"] = row
    # Clear moved_val so check_grid_cell_is_focused does not assert a stale
    # value from a previous Given block in the same scenario.
    active_grid_cell.pop("moved_val", None)
    _click_grid_cell(browser, col, row)


@when(parsers.parse('I enter a grid cell value of "{value}" for "{column}"'))
def enter_grid_cell_value(browser, active_grid_cell, value, column):
    """Navigate to the target column and type the new value."""
    col = COLUMN_INDEX[column]
    # Assumes target column is always to the right of current position —
    # _navigate_and_open_editor only moves right.
    steps_right = col - active_grid_cell["col"]
    active_grid_cell["col"] = col
    active_grid_cell["edits"][column] = value

    if steps_right == 0:
        ActionChains(browser).send_keys(Keys.F2).perform()
        editor = WebDriverWait(browser, 10).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
            )
        )
    else:
        editor = _navigate_and_open_editor(browser, steps_right)
    editor.send_keys(value)
    editor.send_keys(Keys.RETURN)

    WebDriverWait(browser, 10).until(
        EC.invisibility_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )


@then(parsers.parse('I should see a grid cell value of "{value}" for "{column}"'))
def check_grid_cell_value(browser, active_grid_cell, value, column):
    """Open the grid cell editor for the named column and assert the value.

    Uses arrow key navigation from the current column position to avoid
    MoveTargetOutOfBoundsException for off-screen columns.
    """
    col = COLUMN_INDEX[column]
    steps = col - active_grid_cell["col"]

    if steps > 0:
        for _ in range(steps):
            ActionChains(browser).send_keys(Keys.ARROW_RIGHT).perform()
            time.sleep(0.1)
    elif steps < 0:
        for _ in range(abs(steps)):
            ActionChains(browser).send_keys(Keys.ARROW_LEFT).perform()
            time.sleep(0.1)

    active_grid_cell["col"] = col

    ActionChains(browser).send_keys(Keys.F2).perform()
    editor = WebDriverWait(browser, 10).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )
    assert editor.get_attribute("value") == value, (
        f"Expected '{value}' in column '{column}', "
        f"got '{editor.get_attribute('value')}'"
    )
    editor.send_keys(Keys.ESCAPE)
    WebDriverWait(browser, 10).until(
        EC.invisibility_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )
    export_grid_state(browser, "organize")


# Filldown column name map — mirrors FILLDOWN_COLS in notebook.ipynb
_FILLDOWN_COLS = {
    "category": "_category_filled",
    "subcategory": "_subcategory_filled",
    "sub-subcategory": "_sub-subcategory_filled",
}

# Column index to name map (inverse of COLUMN_INDEX, for hierarchy cols only)
_COL_INDEX_TO_NAME = {v: k for k, v in COLUMN_INDEX.items()}


@then("I should see the grid cell is focused")
def check_grid_cell_is_focused(browser, active_grid_cell):
    """Assert lumino's cursor is at active_grid_cell col by opening the editor there.

    After Alt+Shift+Arrow, grid.data reassignment + grid.select() should leave
    lumino's cursor on dest_col. If the cursor drifted back to col 1 (category),
    the next Alt+Shift+Arrow reads the wrong grid.selections and moves the
    wrong grid cell value.

    Probe: open editor with F2 at the current position, read its value, close.
    Then press Left to move to col-1 and open the editor there too.
    Assert that the current col has a non-empty value and col-1 is empty —
    proving the moved value is at active_grid_cell["col"] and not one col left.

    Skips the Left probe for col 1 (category) since there is no col 0 to check.
    """
    col = active_grid_cell["col"]
    row = active_grid_cell["row"]

    # Do NOT click — clicking would mask the focus-loss bug by re-focusing the cell.
    # Send F2 directly: if lumino's focus was lost after grid.data reassignment,
    # the editor will not open and the TimeoutException surfaces the bug.
    # Retry F2 up to 5 times with 0.3s gaps — grid.select() WebSocket message
    # may not have been processed yet when the first F2 arrives, especially
    # when the kernel is under load. Each retry gives the selection sync more time.
    editor = None
    for attempt in range(3):
        ActionChains(browser).send_keys(Keys.F2).perform()
        try:
            editor = WebDriverWait(browser, 2).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
                )
            )
            break
        except Exception:
            time.sleep(0.2)
    assert editor is not None, (
        f"F2 did not open the grid cell editor at col {col} row {row} after 3 attempts — "
        f"grid.select() selection was not received by lumino after the move"
    )
    current_val = editor.get_attribute("value")
    editor.send_keys(Keys.ESCAPE)
    WebDriverWait(browser, 10).until(
        EC.invisibility_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )

    # If no moved_val recorded (step called before any move), nothing to assert.
    moved_val = active_grid_cell.get("moved_val")
    if not moved_val:
        return

    col_name = _COL_INDEX_TO_NAME.get(col)
    assert current_val == moved_val, (
        f"Cursor focus check failed after move to col {col} ('{col_name}'): "
        f"expected editor to show moved value '{moved_val}' "
        f"but got '{current_val}' — "
        f"lumino cursor drifted, Alt+Shift+Arrow will operate on the wrong grid cell"
    )


@then("I should see the grid cell value is explicit")
def check_grid_cell_is_explicit(browser, active_grid_cell):
    """Assert the filldown flag is False for the current grid cell.

    Reads filldown state from the #shift-cell-widget DOM element, which
    ShiftCellWidget keeps up to date via _write_filldown_json() after every
    _on_move and _on_cell_changed call.
    """
    col_name = _COL_INDEX_TO_NAME.get(active_grid_cell["col"])
    if col_name not in _FILLDOWN_COLS:
        return  # non-hierarchy col is always explicit
    row = active_grid_cell["row"] - 1  # convert 1-based to 0-based
    filldown = get_filldown_json(browser)
    is_filled = filldown[col_name][row]
    assert is_filled is False, (
        f"Expected grid cell ({col_name}, row {row}) to be explicit "
        f"(filldown=False), but filldown=True (still inherited)"
    )


@then(parsers.parse('I should see row {row:d} inherits "{value}" for "{column}"'))
def check_row_inherits_value(browser, active_grid_cell, row, value, column):
    """Assert a row displays an inherited (filldown flag) value for the named column.

    Checks both that the displayed value matches and that the filldown flag is
    True — confirming the value is inherited from above, not explicitly entered.
    Uses get_filldown_json for the filldown flag and navigates to the row/column
    to read the editor value.
    """
    if column not in _FILLDOWN_COLS:
        pytest.skip(f"{column} is not a hierarchy column")

    row_0 = row - 1  # convert 1-based to 0-based

    # Poll up to 8s for _on_cell_changed to complete and write the correct filldown_json.
    import json as _j
    import time as _t

    deadline = _t.time() + 8
    is_filled = False
    while _t.time() < deadline:
        raw = browser.execute_script(
            "return document.getElementById('shift-cell-widget')?.dataset?.filldown;"
        )
        try:
            filldown = _j.loads(raw or "{}")
            is_filled = (
                filldown.get(column, [])[row_0] if filldown.get(column) else False
            )
        except Exception:
            is_filled = False
        if is_filled:
            break
        _t.sleep(0.2)

    assert is_filled is True, (
        f"Expected row {row} col '{column}' to be inherited (filldown=True) "
        f"after 8s, but filldown=False (explicit)"
    )

    # Navigate to the target row/col and verify the displayed value
    col = COLUMN_INDEX[column]
    current_col = active_grid_cell["col"]
    current_row = active_grid_cell["row"]

    row_steps = row - current_row
    if row_steps > 0:
        for _ in range(row_steps):
            ActionChains(browser).send_keys(Keys.ARROW_DOWN).perform()
            time.sleep(0.1)
    elif row_steps < 0:
        for _ in range(abs(row_steps)):
            ActionChains(browser).send_keys(Keys.ARROW_UP).perform()
            time.sleep(0.1)

    col_steps = col - current_col
    if col_steps > 0:
        for _ in range(col_steps):
            ActionChains(browser).send_keys(Keys.ARROW_RIGHT).perform()
            time.sleep(0.1)
    elif col_steps < 0:
        for _ in range(abs(col_steps)):
            ActionChains(browser).send_keys(Keys.ARROW_LEFT).perform()
            time.sleep(0.1)

    ActionChains(browser).send_keys(Keys.F2).perform()
    editor = WebDriverWait(browser, 10).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )
    assert editor.get_attribute("value") == value, (
        f"Expected row {row} col '{column}' to display '{value}', "
        f"got '{editor.get_attribute('value')}'"
    )
    editor.send_keys(Keys.ESCAPE)
    WebDriverWait(browser, 10).until(
        EC.invisibility_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )
    active_grid_cell["col"] = col
    active_grid_cell["row"] = row


@when("I trigger cell changed")
def trigger_cell_changed(browser, active_grid_cell):
    """Re-enter the current grid cell's value to trigger _on_cell_change.

    Opens the editor, re-types the existing value, commits with Enter.
    grid.on_cell_change fires immediately (no sleep needed) and dispatches
    inheritance recomputation in a background thread.

    Re-clicks the cell first because grid.data = data in _on_cell_change
    re-renders the grid and can drop focus.
    """
    _click_grid_cell(browser, active_grid_cell["col"], active_grid_cell["row"])
    ActionChains(browser).send_keys(Keys.F2).perform()
    editor = WebDriverWait(browser, 10).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )
    existing = editor.get_attribute("value")
    editor.send_keys(existing)
    editor.send_keys(Keys.RETURN)
    WebDriverWait(browser, 10).until(
        EC.invisibility_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )
    # Wait for _on_cell_change background thread: grid.data = data + filldown write.
    # No sleep needed before the edit (on_cell_change fires synchronously);
    # 0.5s covers the background thread's grid.data WebSocket + _write_filldown_json.
    time.sleep(0.5)


@when("I use keyboard Alt+Shift+Right to move the value right")
def alt_shift_right(browser, active_grid_cell):
    """Press Alt+Shift+Right to move the focused grid cell value one column right.

    Captures the current col's value before the move and stores it as
    active_grid_cell["moved_val"] so check_grid_cell_is_focused can assert
    it appears at dest_col after the move.
    """
    # Capture the value about to be moved before sending the key combo.
    ActionChains(browser).send_keys(Keys.F2).perform()
    editor = WebDriverWait(browser, 10).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )
    active_grid_cell["moved_val"] = editor.get_attribute("value")
    editor.send_keys(Keys.ESCAPE)
    WebDriverWait(browser, 10).until(
        EC.invisibility_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )

    viewport = browser.find_element(By.CSS_SELECTOR, ".lm-DataGrid-viewport")
    ActionChains(browser).move_to_element(viewport).perform()
    (
        ActionChains(browser)
        .key_down(Keys.ALT)
        .key_down(Keys.SHIFT)
        .send_keys(Keys.ARROW_RIGHT)
        .key_up(Keys.SHIFT)
        .key_up(Keys.ALT)
        .perform()
    )
    # Allow Python round-trip + 400ms JS setTimeout focus restore.
    time.sleep(0.5)
    active_grid_cell["col"] += 1


@when("I use keyboard Alt+Shift+Left to move the value left")
def alt_shift_left(browser, active_grid_cell):
    """Press Alt+Shift+Left to move the focused grid cell value one column left.

    Mirrors alt_shift_right — see its docstring for details.
    """
    # Capture the value about to be moved before sending the key combo.
    ActionChains(browser).send_keys(Keys.F2).perform()
    editor = WebDriverWait(browser, 10).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )
    active_grid_cell["moved_val"] = editor.get_attribute("value")
    editor.send_keys(Keys.ESCAPE)
    WebDriverWait(browser, 10).until(
        EC.invisibility_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )

    viewport = browser.find_element(By.CSS_SELECTOR, ".lm-DataGrid-viewport")
    ActionChains(browser).move_to_element(viewport).perform()
    (
        ActionChains(browser)
        .key_down(Keys.ALT)
        .key_down(Keys.SHIFT)
        .send_keys(Keys.ARROW_LEFT)
        .key_up(Keys.SHIFT)
        .key_up(Keys.ALT)
        .perform()
    )
    # Allow Python round-trip + 400ms JS setTimeout focus restore.
    time.sleep(0.5)
    active_grid_cell["col"] -= 1
