"""Step definitions for deleting data in the grid."""

import time

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from tests.conftest import grid_cell_offset
from tests.step_defs.test_update_steps import COLUMN_INDEX, _open_grid_cell_editor

# Load all scenarios from the feature file
scenarios("../../features/delete_datagrid.feature")


@pytest.fixture
def target_grid_cell():
    """Initializes shared state dict to track the grid cell or row targeted for deletion."""
    return {"row": None, "col": None}


@given(parsers.parse('I focus on the "{column}" grid cell in row {row:d}'))
def click_to_focus_grid_cell(browser, target_grid_cell, column, row):
    """Single-click the canvas to focus the specified grid cell."""
    col = COLUMN_INDEX[column]
    target_grid_cell["col"] = col
    target_grid_cell["row"] = row

    canvas = browser.find_element(By.CSS_SELECTOR, ".lm-DataGrid-viewport canvas")
    x, y = grid_cell_offset(canvas, col, row)
    (
        ActionChains(browser)
        .move_to_element_with_offset(canvas, x, y)
        .pause(3)
        .click()
        .pause(3)
        .perform()
    )


@when("I use the keyboard to delete the grid cell contents")
def delete_grid_cell_contents(browser):
    """Press Delete to clear the focused grid cell(s) value.

    lumino's onDelete handler sets selected grid cells to null when Delete is pressed.
    Source: .venv/share/jupyter/lab/staging/node_modules/@lumino/datagrid/src/basickeyhandler.ts
    """
    ActionChains(browser).send_keys(Keys.DELETE).perform()
    time.sleep(3)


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
    # Workaround: click first data cell in row, then Ctrl+Shift+Right.
    canvas = browser.find_element(By.CSS_SELECTOR, ".lm-DataGrid-viewport canvas")
    x, y = grid_cell_offset(canvas, 1, row)
    print(f"select_row: row={row} x={x:.1f} y={y:.1f} canvas_size={canvas.size}")
    time.sleep(3)
    (
        ActionChains(browser)
        .move_to_element_with_offset(canvas, x, y)
        .pause(3)
        .click()
        .pause(3)
        .perform()
    )
    time.sleep(3)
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
    """Re-open each data column editor in the row and assert all values are empty."""
    for column, col in COLUMN_INDEX.items():
        editor = _open_grid_cell_editor(browser, col, row)
        assert editor.get_attribute("value") == "", (
            f"Expected empty grid cell in column '{column}', "
            f"got '{editor.get_attribute('value')}'"
        )
        editor.send_keys(Keys.ESCAPE)
        WebDriverWait(browser, 10).until(
            EC.invisibility_of_element_located(
                (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
            )
        )
