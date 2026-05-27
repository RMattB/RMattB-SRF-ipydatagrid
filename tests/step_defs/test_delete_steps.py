"""Step definitions for deleting data in the grid."""

import time

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from tests.conftest import CELL_HEIGHT, HEADER_HEIGHT, grid_cell_offset
from tests.step_defs.test_update_steps import COLUMN_INDEX, _open_grid_cell_editor

# Load all scenarios from the feature file
scenarios("../../features/delete_datagrid.feature")


@pytest.fixture
def target_grid_cell():
    """Initializes shared state dict to track the grid cell or row targeted for deletion."""
    return {"row": None, "col": None}


@given(parsers.parse('I focus on the "{column}" grid cell in row {row:d}'))
def focus_grid_cell(browser, target_grid_cell, column, row):
    """Single-click the canvas to focus the specified grid cell."""
    col = COLUMN_INDEX[column]
    target_grid_cell["col"] = col
    target_grid_cell["row"] = row

    canvas = browser.find_element(By.CSS_SELECTOR, ".lm-DataGrid-viewport canvas")
    x, y = grid_cell_offset(canvas, col, row)
    ActionChains(browser).move_to_element_with_offset(canvas, x, y).pause(
        0.3
    ).click().pause(0.3).perform()


@when("I use the keyboard to delete the grid cell contents")
def delete_grid_cell_contents(browser):
    """Press Delete to clear the focused grid cell(s) value.

    lumino's onDelete handler sets selected grid cells to null when Delete is pressed.
    Source: .venv/share/jupyter/lab/staging/node_modules/@lumino/datagrid/src/basickeyhandler.ts
    """
    ActionChains(browser).send_keys(Keys.DELETE).perform()
    time.sleep(0.3)


@then("the grid cell value should be empty")
def grid_cell_value_is_empty(browser, target_grid_cell):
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
    target_grid_cell["row"] = row
    target_grid_cell["col"] = None

    # Use the viewport element (not canvas) so offset is relative to the visible area.
    # The canvas is wider than the viewport (1024 vs 784), so using canvas centre
    # gives wrong clientX. viewport.width == visible grid width.
    viewport = browser.find_element(By.CSS_SELECTOR, ".lm-DataGrid-viewport")
    viewport_width = viewport.size["width"]
    viewport_height = viewport.size["height"]

    # Row header centre: lx=29 (centre of 64px header)
    # y uses same empirical correction as grid_cell_offset (-15)
    tl_x = 29
    tl_y = int(HEADER_HEIGHT + CELL_HEIGHT * (row - 1) + CELL_HEIGHT / 2) - 15

    cx = tl_x - viewport_width / 2
    cy = tl_y - viewport_height / 2

    # Move to position to show triangle, then dispatch mousedown via JS
    # ActionChains.click() may not fire mousedown+mouseup separately as lumino expects
    ActionChains(browser).move_to_element_with_offset(viewport, cx, cy).pause(
        1
    ).perform()

    # Compute absolute clientX/Y for the JS dispatch
    vr = browser.execute_script("return arguments[0].getBoundingClientRect()", viewport)
    client_x = vr["left"] + tl_x
    client_y = vr["top"] + tl_y
    browser.execute_script(
        """
        var el = arguments[0];
        var x = arguments[1];
        var y = arguments[2];
        el.dispatchEvent(new MouseEvent('mousedown', {bubbles:true, cancelable:true, clientX:x, clientY:y, button:0}));
        el.dispatchEvent(new MouseEvent('mouseup',   {bubbles:true, cancelable:true, clientX:x, clientY:y, button:0}));
        el.dispatchEvent(new MouseEvent('click',     {bubbles:true, cancelable:true, clientX:x, clientY:y, button:0}));
    """,
        viewport,
        client_x,
        client_y,
    )
    time.sleep(0.3)


@then(parsers.parse("all grid cell values in row {row:d} should be empty"))
def all_row_grid_cell_values_empty(browser, row):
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
