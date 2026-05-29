"""Step definitions for populating data in the grid.

Steps are duplicated from test_update_steps.py - pytest-bdd requires step
decorators to be registered in each test module, not shared via import.
"""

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
from tests.step_defs.test_update_steps import COLUMN_INDEX, _open_grid_cell_editor

# Load all scenarios from the feature file
scenarios("../../features/populate_datagrid.feature")


@pytest.fixture
def active_grid_cell():
    """Initializes shared state dict to track the currently focused grid cell col/row across steps."""
    return {"row": None, "col": None, "edits": {}}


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
    """Re-open each edited grid cell editor and assert the committed value."""
    row = active_grid_cell["row"]
    for column, value in active_grid_cell["edits"].items():
        col = COLUMN_INDEX[column]
        editor = _open_grid_cell_editor(browser, col, row)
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
