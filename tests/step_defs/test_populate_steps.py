"""Step definitions for populating data in the grid.

Steps are duplicated from test_update_steps.py - pytest-bdd requires step
decorators to be registered in each test module, not shared via import.
"""

import time

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from tests.conftest import export_grid_state
from tests.step_defs.test_update_steps import (
    COLUMN_INDEX,
    _click_grid_cell,
    _navigate_and_open_editor,
)

# Load all scenarios from the feature file
scenarios("../../features/populate_datagrid.feature")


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
    """Navigate to each edited column and assert the committed value."""
    # cursor is already at col 1 (save_notebook reset it)
    # navigate to first edited column
    first_col = COLUMN_INDEX[next(iter(active_grid_cell["edits"]))]
    for _ in range(first_col - 1):
        ActionChains(browser).send_keys(Keys.ARROW_RIGHT).perform()
        time.sleep(0.1)

    current_col = first_col
    for column, value in active_grid_cell["edits"].items():
        col = COLUMN_INDEX[column]
        for _ in range(col - current_col):
            ActionChains(browser).send_keys(Keys.ARROW_RIGHT).perform()
            time.sleep(0.1)
        current_col = col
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
    export_grid_state(browser, "populate")
