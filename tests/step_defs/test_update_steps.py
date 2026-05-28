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

# Load all scenarios from the feature file
scenarios("../../features/update_datagrid.feature")


@pytest.fixture
def active_grid_cell():
    """Initializes shared state dict to track the currently focused grid cell col/row across steps."""
    return {}


def _open_grid_cell_editor(browser, col, row, retries=3):
    """Re-fetch canvas, single-click to focus, double-click to enter grid cell edit mode.

    Retries on StaleElementReferenceException in case the canvas re-renders.
    """
    for attempt in range(retries):
        try:
            # Use viewport (not canvas) - canvas is wider than visible area so
            # Marionette clips its centre, giving wrong clientX coordinates.
            # viewport.width == visible grid width, giving correct centre.
            viewport = browser.find_element(By.CSS_SELECTOR, ".lm-DataGrid-viewport")
            x, y = grid_cell_offset(viewport, col, row)
            ActionChains(browser).move_to_element_with_offset(viewport, x, y).pause(
                1
            ).click().pause(1).perform()
            ActionChains(browser).move_to_element_with_offset(viewport, x, y).pause(
                1
            ).double_click().pause(1).perform()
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
def focused_on_col_row(active_grid_cell, col, row):
    """Store col/row for use in When step."""
    active_grid_cell["col"] = col
    active_grid_cell["row"] = row


@when(parsers.parse('I enter a grid cell value of "{value}" for "{column}"'))
def enter_grid_cell_value(browser, active_grid_cell, value, column):
    """Open the grid cell editor and type the new value atomically, then commit with Enter."""
    editor = _open_grid_cell_editor(
        browser, active_grid_cell["col"], active_grid_cell["row"]
    )
    # Select all existing content and overtype - avoids stale element from clear()
    editor.send_keys(Keys.CONTROL + "a")
    editor.send_keys(value)
    editor.send_keys(Keys.RETURN)

    # Wait for the editor to disappear (edit mode exited)
    WebDriverWait(browser, 10).until(
        EC.invisibility_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-cellEditorInput")
        )
    )


@then(parsers.parse('I should see a grid cell value of "{value}" for "{column}"'))
def see_grid_cell_value(browser, active_grid_cell, value, column):
    """Assert the committed value by re-opening the grid cell editor."""
    # Canvas has no readable DOM text - re-open editor to inspect committed value,
    # then cancel without changing it.
    editor = _open_grid_cell_editor(
        browser, active_grid_cell["col"], active_grid_cell["row"]
    )
    assert editor.get_attribute("value") == value
    editor.send_keys(Keys.ESCAPE)
