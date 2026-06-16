"""Step definitions for updating data in the grid."""

import time

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from tests.conftest import export_grid_state, nav_to_grid_cell

# inaccurate: https://github.com/jupyter-widgets/ipydatagrid/blob/main/examples/CellEditing.ipynb
# See actual tested keys in README.md ### Feature: Create

# Load all scenarios from the feature file
scenarios("../../features/update_datagrid.feature")

# Column name to 1-based index mapping (matches samples.csv order)
COLUMN_INDEX = {
    "category": 1,
    "subcategory": 2,
    "sub-subcategory": 3,
    "item or task": 4,
    "supplier": 5,
    "each": 6,
    "qty": 7,
    "extended": 8,
    "shipping": 9,
    "urgency": 10,
    "importance": 11,
    "how/sop": 12,
    "why/rationale": 13,
    "notes 1 label": 14,
    "notes 1 value": 15,
    "notes 2 label": 16,
    "notes 2 value": 17,
    "notes 3 label": 18,
    "notes 3 value": 19,
    "modified": 20,
}


@pytest.fixture
def active_grid_cell():
    """Initializes shared state dict to track the currently focused grid cell col/row across steps."""
    return {"row": None, "col": None, "edits": {}}


def _click_grid_cell(browser, col, row):
    """Focus the grid cell at (col, row) using keyboard navigation.

    Name retained for call-site compatibility. Uses nav_to_grid_cell so
    focus is immune to variable column widths introduced in fa27eea.
    """
    nav_to_grid_cell(browser, col, row)


def _open_grid_cell_editor(browser, col, row, retries=3):
    """Click a grid cell and open its editor with F2.

    Only used for the initial cell click. Subsequent columns should use
    arrow key navigation + F2 via _navigate_and_open_editor().

    Both F2 and Ctrl+A open the editor per ipydatagrid's keydown handler, which
    starts editing for any key matching /[a-zA-Z0-9-_ ]/. F2 (keyCode 113) maps
    to 'q' and Ctrl+A (keyCode 65) maps to 'A' via String.fromCharCode - both
    accidentally match. F2 is used here because Ctrl+A leaks the 'a' character
    into the editor input when the canvas does not have focus.

    Grid cell values are rendered on an HTML <canvas> and cannot be read directly
    by Selenium or any browser automation tool. F2 causes ipydatagrid to
    superimpose a real <input> DOM element over the canvas at the grid cell's
    coordinates. All grid cell value assertions in this test suite read from
    that <input> via .get_attribute('value') — not from the canvas.

    Canvas rendering call chain (lumino DataGrid):
      grid.data = data                          (Python → WebSocket → JS)
        → DataGrid.dataModel setter             (datagrid.ts)
            → DataGrid.repaintContent()         (posts async PaintRequest message)
                → DataGrid._onViewportPaintRequest()
                    → DataGrid.paintContent()   (primary paint entry point)
                        → DataGrid._drawCells() (iterates every visible grid cell)
                            → TextRenderer.paint(gc, config)  (cellrenderer.ts / textrenderer.ts)
                                → TextRenderer.drawBackground() → gc.fillRect()  (grid cell bg)
                                → TextRenderer.drawText()       → gc.fillText()  (grid cell text)
    gc is a GraphicsContext wrapping an off-screen buffer; cells are blitted to
    the visible canvas via DataGrid._blitContent() after painting.

    Retries on StaleElementReferenceException in case the canvas re-renders.
    """
    for attempt in range(retries):
        try:
            _click_grid_cell(browser, col, row)
            ActionChains(browser).send_keys(Keys.F2).perform()
            return WebDriverWait(browser, 10).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
                )
            )
        except StaleElementReferenceException:
            if attempt == retries - 1:
                raise
            time.sleep(0.5)


def _navigate_and_open_editor(browser, steps_right):
    """Navigate right by steps_right columns using arrow keys, then open editor with F2.

    Avoids coordinate calculation and MoveTargetOutOfBoundsException for
    columns beyond the visible viewport width.
    """
    for _ in range(steps_right):
        ActionChains(browser).send_keys(Keys.ARROW_RIGHT).perform()
        time.sleep(0.1)
    ActionChains(browser).send_keys(Keys.F2).perform()
    return WebDriverWait(browser, 10).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )


@given(parsers.parse("I am focused on col {col:d} in row {row:d}"))
def store_focused_col_row(browser, active_grid_cell, col, row):
    """Click the starting grid cell and store col/row for use in When step."""
    active_grid_cell["col"] = col
    active_grid_cell["row"] = row
    _click_grid_cell(browser, col, row)


@when(parsers.parse('I enter a grid cell value of "{value}" for "{column}"'))
def enter_grid_cell_value(browser, active_grid_cell, value, column):
    """Navigate to the target column and type the new value.

    Uses arrow key navigation from the current column to avoid coordinate
    calculation and MoveTargetOutOfBoundsException for off-screen columns.
    """
    col = COLUMN_INDEX[column]
    steps_right = col - active_grid_cell["col"]
    active_grid_cell["col"] = col
    active_grid_cell["edits"][column] = value

    if steps_right == 0:
        # Already on this column - just open editor
        ActionChains(browser).send_keys(Keys.F2).perform()
        editor = WebDriverWait(browser, 10).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
            )
        )
    else:
        editor = _navigate_and_open_editor(browser, steps_right)
    # F2 pre-selects all existing text - just overtype with new value
    editor.send_keys(value)
    editor.send_keys(Keys.RETURN)

    # Wait for the grid cell editor to disappear (edit mode exited)
    WebDriverWait(browser, 10).until(
        EC.invisibility_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )


@when("I save the notebook")
def save_notebook(browser):
    """Save the notebook file with Ctrl+S, then reset grid scroll to col 1."""
    browser.find_element(By.TAG_NAME, "body").send_keys(Keys.CONTROL + "s")
    time.sleep(1)
    # Return cursor to col 1 so Then step navigates from a known position
    ActionChains(browser).send_keys(Keys.ESCAPE).perform()
    (
        ActionChains(browser)
        .key_down(Keys.CONTROL)
        .send_keys(Keys.ARROW_LEFT)
        .key_up(Keys.CONTROL)
        .perform()
    )


@then("the grid cell values should be saved in the notebook")
def check_grid_cell_values_saved(browser, active_grid_cell):
    """Navigate to each edited column and assert the committed value.

    Uses arrow key navigation to avoid coordinate issues for off-screen columns.
    Note: window.jupyterapp becomes undefined after cells run and grid is edited,
    so reading from the kernel is not reliable. Workaround: re-open editor and
    read editor.get_attribute('value') instead.
    """
    # cursor is already at col 1 (save_notebook reset it)
    # navigate to first edited column
    first_col = COLUMN_INDEX[next(iter(active_grid_cell["edits"]))]
    for _ in range(first_col - 1):
        ActionChains(browser).send_keys(Keys.ARROW_RIGHT).perform()
        time.sleep(0.1)

    current_col = first_col
    for column, value in active_grid_cell["edits"].items():
        col = COLUMN_INDEX[column]
        # Navigate from current position to target column
        for _ in range(col - current_col):
            ActionChains(browser).send_keys(Keys.ARROW_RIGHT).perform()
            time.sleep(0.1)
        current_col = col
        # Open editor with F2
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
    # Escape edit mode then reset grid scroll to col 1 so next test starts from known position
    ActionChains(browser).send_keys(Keys.ESCAPE).perform()
    (
        ActionChains(browser)
        .key_down(Keys.CONTROL)
        .send_keys(Keys.ARROW_LEFT)
        .key_up(Keys.CONTROL)
        .perform()
    )
    export_grid_state(browser, "update")


@then(parsers.parse('I should see a grid cell value of "{value}" for "{column}"'))
def check_grid_cell_value(browser, active_grid_cell, value, column):
    """Navigate to the named column and assert its current editor value."""
    col = COLUMN_INDEX[column]
    current_col = active_grid_cell["col"]
    steps = col - current_col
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
    actual = editor.get_attribute("value")
    editor.send_keys(Keys.ESCAPE)
    WebDriverWait(browser, 10).until(
        EC.invisibility_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )
    assert actual == value, f"Expected '{value}' in column '{column}', got '{actual}'"


@then(parsers.parse('I should see a timestamp within 2 minute ago in "{column}"'))
def check_timestamp_within_one_minute(browser, active_grid_cell, column):
    """Navigate to the named column and assert its value is an ISO timestamp within 2 minute ago.

    The modified column is set by _on_cell_change on every cell edit.
    Format: ISO 8601 e.g. "2026-06-03T14:32:01"
    """
    from datetime import datetime, timedelta

    col = COLUMN_INDEX[column]
    current_col = active_grid_cell["col"]
    steps = col - current_col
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
    val = editor.get_attribute("value")
    editor.send_keys(Keys.ESCAPE)
    WebDriverWait(browser, 10).until(
        EC.invisibility_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )

    assert val, f"Expected a timestamp in '{column}', got empty string"
    try:
        ts = datetime.fromisoformat(val)
    except ValueError:
        raise AssertionError(f"Expected ISO timestamp in '{column}', got '{val}'")

    now = datetime.now()
    delta = now - ts
    assert delta < timedelta(minutes=2), (
        f"Expected timestamp in '{column}' to be within 2 minute ago, "
        f"but got '{val}' which is {delta.total_seconds():.0f}s ago"
    )
