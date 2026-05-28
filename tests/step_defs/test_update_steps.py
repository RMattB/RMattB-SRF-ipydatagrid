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

from tests.conftest import grid_cell_offset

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
    "ext": 8,
    "shipping": 9,
    "urgency": 10,
    "importance": 11,
    "sop": 12,
    "notes label 1": 13,
    "notes value 1": 14,
    "notes label 2": 15,
    "notes value 2": 16,
    "notes label 3": 17,
    "notes value 3": 18,
}


@pytest.fixture
def active_grid_cell():
    """Initializes shared state dict to track the currently focused grid cell col/row across steps."""
    return {"row": None, "col": None, "edits": {}}


def _open_grid_cell_editor(browser, col, row, retries=3):
    """Single-click to focus the grid cell, then F2 to open the grid cell editor.

    Both F2 and Ctrl+A open the editor per ipydatagrid's keydown handler, which
    starts editing for any key matching /[a-zA-Z0-9-_ ]/. F2 (keyCode 113) maps
    to 'q' and Ctrl+A (keyCode 65) maps to 'A' via String.fromCharCode - both
    accidentally match. F2 is used here because Ctrl+A leaks the 'a' character
    into the editor input when the canvas does not have focus.

    Uses viewport element (not canvas) - canvas is wider than visible area so
    Marionette clips its centre, giving wrong clientX coordinates.
    viewport.width == visible grid width, giving correct centre.

    Retries on StaleElementReferenceException in case the canvas re-renders.
    """
    for attempt in range(retries):
        try:
            viewport = browser.find_element(By.CSS_SELECTOR, ".lm-DataGrid-viewport")
            x, y = grid_cell_offset(viewport, col, row)
            ActionChains(browser).move_to_element_with_offset(viewport, x, y).pause(
                1
            ).click().pause(1).perform()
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


@given(parsers.parse("I am focused on col {col:d} in row {row:d}"))
def store_focused_col_row(active_grid_cell, col, row):
    """Store col/row for use in When step."""
    active_grid_cell["col"] = col
    active_grid_cell["row"] = row


@when(parsers.parse('I enter a grid cell value of "{value}" for "{column}"'))
def enter_grid_cell_value(browser, active_grid_cell, value, column):
    """Open the grid cell editor for the named column and type the new value atomically."""
    col = COLUMN_INDEX[column]
    active_grid_cell["col"] = col
    active_grid_cell["edits"][column] = value

    editor = _open_grid_cell_editor(browser, col, active_grid_cell["row"])
    # F2 pre-selects all existing text - just overtype with new value
    time.sleep(0.3)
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
    """Save the notebook file with Ctrl+S."""
    browser.find_element(By.TAG_NAME, "body").send_keys(Keys.CONTROL + "s")
    time.sleep(1)


@then("the grid cell values should be saved in the notebook")
def check_grid_cell_values_saved(browser, active_grid_cell):
    """Re-open each edited grid cell editor and assert the committed value.

    Note: window.jupyterapp becomes undefined after cells run and grid is edited,
    so reading from the kernel via window.jupyterapp.serviceManager is not reliable
    here. Root cause unknown - needs investigation. Current workaround: re-open
    the grid cell editor and read editor.get_attribute('value') instead.
    """
    row = active_grid_cell["row"]
    for column, value in active_grid_cell["edits"].items():
        col = COLUMN_INDEX[column]
        editor = _open_grid_cell_editor(browser, col, row)
        assert editor.get_attribute("value") == value, (
            f"Expected '{value}' in column '{column}', "
            f"got '{editor.get_attribute('value')}'"
        )
        editor.send_keys(Keys.ESCAPE)
        # Wait for the grid cell editor to close before moving to next grid cell
        WebDriverWait(browser, 10).until(
            EC.invisibility_of_element_located(
                (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
            )
        )
