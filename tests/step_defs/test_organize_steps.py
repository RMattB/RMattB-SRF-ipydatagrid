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

from tests.conftest import export_grid_state, get_shadow_json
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


# Shadow column name map — mirrors SHADOW_COLS in notebook.ipynb
_SHADOW_COLS = {
    "category": "_category_inherited",
    "subcategory": "_subcategory_inherited",
    "sub-subcategory": "_sub-subcategory_inherited",
}

# Column index to name map (inverse of COLUMN_INDEX, for hierarchy cols only)
_COL_INDEX_TO_NAME = {v: k for k, v in COLUMN_INDEX.items()}


@then("I should see the grid cell value is explicit")
def check_grid_cell_is_explicit(browser, active_grid_cell):
    """Assert the shadow (inherited) flag is False for the current grid cell.

    Reads shadow state from the #shift-cell-widget DOM element, which
    ShiftCellWidget keeps up to date via _write_shadow_json() after every
    _on_move and _on_cell_changed call.
    """
    col_name = _COL_INDEX_TO_NAME.get(active_grid_cell["col"])
    if col_name not in _SHADOW_COLS:
        return  # non-hierarchy col is always explicit
    row = active_grid_cell["row"] - 1  # convert 1-based to 0-based
    shadow = get_shadow_json(browser)
    is_inherited = shadow[col_name][row]
    assert is_inherited is False, (
        f"Expected grid cell ({col_name}, row {row}) to be explicit "
        f"(shadow=False), but shadow=True (still inherited)"
    )


@then(parsers.parse('I should see row {row:d} inherits "{value}" for "{column}"'))
def check_row_inherits_value(browser, active_grid_cell, row, value, column):
    """Assert a row displays an inherited (shadow) value for the named column.

    Checks both that the displayed value matches and that the shadow flag is
    True — confirming the value is inherited from above, not explicitly entered.
    Uses get_shadow_json for the shadow flag and navigates to the row/column
    to read the editor value.
    """
    if column not in _SHADOW_COLS:
        pytest.skip(f"{column} is not a hierarchy column")

    row_0 = row - 1  # convert 1-based to 0-based
    shadow = get_shadow_json(browser)
    is_inherited = shadow[column][row_0]
    assert is_inherited is True, (
        f"Expected row {row} col '{column}' to be inherited (shadow=True), "
        f"but shadow=False (explicit)"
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
    """Re-enter the current grid cell's value to fire _on_cell_changed.

    Opens the editor on the current grid cell, re-types the existing value,
    and commits with Enter. This fires the MutationObserver -> setCellchanged
    -> _on_cell_changed chain without navigating away, which is the real-world
    trigger that could overwrite a moved value if explicit marking in
    _on_move/_user_data is not working correctly.

    Re-clicks the cell first because grid.data reassignment in _on_cell_changed
    re-renders the grid and loses focus.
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
    # Wait for _on_cell_changed background thread to complete
    time.sleep(0.6)


@when("I use keyboard Alt+Shift+Right to move the value right")
def alt_shift_right(browser, active_grid_cell):
    """Press Alt+Shift+Right to move the focused grid cell value one column right.

    The ShiftCellWidget IPyReact handler intercepts this combo and swaps the
    value with the adjacent column, then updates the grid selection to follow.
    After the move, active_grid_cell col is incremented to track the new position.
    """
    viewport = browser.find_element(By.CSS_SELECTOR, ".lm-DataGrid-viewport")
    # Move cursor/pointer to viewport so lumino receives the keydown — without a click
    # that would change the grid cell selection.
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
    # Allow Python kernel round-trip for set_cell_value_by_index + select()
    time.sleep(0.2)
    active_grid_cell["col"] += 1


@when("I use keyboard Alt+Shift+Left to move the value left")
def alt_shift_left(browser, active_grid_cell):
    """Press Alt+Shift+Left to move the focused grid cell value one column left.

    Mirrors alt_shift_right — see its docstring for details.
    """
    viewport = browser.find_element(By.CSS_SELECTOR, ".lm-DataGrid-viewport")
    # Move cursor/pointer to viewport so lumino receives the keydown — without a click
    # that would change the grid cell selection.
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
    time.sleep(0.2)
    active_grid_cell["col"] -= 1
