"""Step definitions for deleting data in the grid."""

import time

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from tests.conftest import export_grid_state, nav_to_grid_cell
from tests.step_defs.test_update_steps import (
    COLUMN_INDEX,
    _open_grid_cell_editor,
    enter_grid_cell_value,
)


@then(parsers.parse('I enter a grid cell value of "{value}" for "{column}"'))
def restore_grid_cell_value(browser, active_grid_cell, value, column):
    """Restore a grid cell value after deletion (Then-keyword alias for enter_grid_cell_value)."""
    enter_grid_cell_value(browser, active_grid_cell, value, column)


# Load all scenarios from the feature file
scenarios("../../features/delete_datagrid.feature")


@pytest.fixture
def target_grid_cell():
    """Initializes shared state dict to track the grid cell or row targeted for deletion."""
    return {"row": None, "col": None}


@pytest.fixture
def active_grid_cell():
    """Shared state dict for enter_grid_cell_value step (col/row/edits tracking)."""
    return {"row": None, "col": None, "edits": {}}


@given(parsers.parse('I focus on the "{column}" grid cell in row {row:d}'))
def click_to_focus_grid_cell(browser, target_grid_cell, active_grid_cell, column, row):
    """Focus the specified grid cell using keyboard navigation."""
    col = COLUMN_INDEX[column]
    target_grid_cell["col"] = col
    target_grid_cell["row"] = row
    active_grid_cell["col"] = col
    active_grid_cell["row"] = row
    nav_to_grid_cell(browser, col, row)


@when("I use the keyboard to delete the grid cell contents")
def delete_grid_cell_contents(browser):
    """Press Delete to clear the focused grid cell(s) value.

    lumino's onDelete handler sets selected grid cells to null when Delete is pressed.
    Source: .venv/share/jupyter/lab/staging/node_modules/@lumino/datagrid/src/basickeyhandler.ts
    """
    # Send Delete to viewport which has lumino's keydown listener registered
    viewport = browser.find_element(By.CSS_SELECTOR, ".lm-DataGrid-viewport")
    ActionChains(browser).move_to_element(viewport).send_keys(Keys.DELETE).perform()
    # Wait for _on_cell_change background thread to recompute inheritance
    # and send grid.data = data to the browser, then for the ShiftCellWidget
    # filldown_json useEffect to call viewport.focus().
    time.sleep(3.0)
    # Scroll grid back to col 1 - Ctrl+Left jumps to col 0 and scrolls there
    (
        ActionChains(browser)
        .key_down(Keys.CONTROL)
        .send_keys(Keys.ARROW_LEFT)
        .key_up(Keys.CONTROL)
        .perform()
    )


@then("the grid cell value should be empty")
def check_grid_cell_value_is_empty(browser, target_grid_cell):
    """Re-open the grid cell editor and assert the value is empty."""
    editor = _open_grid_cell_editor(
        browser, target_grid_cell["col"], target_grid_cell["row"]
    )
    assert editor.get_attribute("value") == "", (
        f"Expected empty grid cell, got '{editor.get_attribute('value')}'"
    )
    editor.send_keys(Keys.ESCAPE)
    WebDriverWait(browser, 10).until(
        EC.invisibility_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )


@given(parsers.parse("I select row {row:d}"))
def select_row(browser, target_grid_cell, row):
    """Click the row header to select the entire row.

    The row header spans lx=0 to lx=64 in lumino's hitTest coordinate space
    where lx = clientX - viewport.left.

    Investigation notes:
    * cursor position is confirmed correct at lx=29, ly=55 over row header centre
    * JS mousedown/mouseup/click dispatched directly to viewport at clientX/Y
    * row header is NOT selected despite correct coordinates
    * problem is not cursor position - something else prevents row header selection
    * possible causes: lumino mousedown handler not receiving the event,
      event being intercepted, or selection_mode preventing row selection
    * TODO: investigate lumino _evtMouseDown and basicmousehandler.onMouseDown
      with debugger while dispatching the JS event
    """

    # Row header click does not select the row despite correct coordinates.
    # See README.md canvas testing options for investigation notes.
    # Workaround: navigate to first data cell in row via keyboard, then Ctrl+Shift+Right.
    nav_to_grid_cell(browser, 1, row)
    time.sleep(0.2)
    (
        ActionChains(browser)
        .key_down(Keys.CONTROL)
        .key_down(Keys.SHIFT)
        .send_keys(Keys.ARROW_RIGHT)
        .key_up(Keys.SHIFT)
        .key_up(Keys.CONTROL)
        .perform()
    )
    time.sleep(3)


@then(parsers.parse("all grid cell values in row {row:d} should be empty"))
def check_all_row_grid_cell_values_are_empty(browser, row):
    """Navigate to each column with arrow keys and assert the editor value is empty.

    Uses arrow key navigation instead of clicking to avoid MoveTargetOutOfBoundsException
    for columns beyond the visible viewport width.
    """

    for column in COLUMN_INDEX:
        if column == "modified":
            ActionChains(browser).send_keys(Keys.ARROW_RIGHT).perform()
            time.sleep(0.1)
            continue
        # Re-focus viewport before F2 — Escape-after-edit or grid.data reassignment
        # can drop viewport focus mid-loop.
        browser.execute_script(
            "const vp = document.querySelector('.lm-DataGrid-viewport'); if (vp) vp.focus();"
        )
        ActionChains(browser).send_keys(Keys.F2).perform()
        editor = WebDriverWait(browser, 10).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
            )
        )
        assert editor.get_attribute("value") == "", (
            f"Expected empty grid cell in column '{column}', "
            f"got '{editor.get_attribute('value')}'"
        )
        # Escape to close editor, then move right to next column
        editor.send_keys(Keys.ESCAPE)
        WebDriverWait(browser, 10).until(
            EC.invisibility_of_element_located(
                (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
            )
        )
        ActionChains(browser).send_keys(Keys.ARROW_RIGHT).perform()
        time.sleep(0.1)

    # Escape edit mode then reset grid scroll to col 1
    ActionChains(browser).send_keys(Keys.ESCAPE).perform()
    (
        ActionChains(browser)
        .key_down(Keys.CONTROL)
        .send_keys(Keys.ARROW_LEFT)
        .key_up(Keys.CONTROL)
        .perform()
    )
    export_grid_state(browser, "delete")
