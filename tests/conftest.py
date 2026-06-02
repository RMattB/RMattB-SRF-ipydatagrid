"""Shared pytest fixtures for behavioral tests."""

import os

import pytest
from selenium.webdriver import Firefox
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

JUPYTERLAB_URL = "http://localhost:8888/lab/workspaces/auto-t/tree/notebook.ipynb"

# ipydatagrid grid cell dimensions (px)
CELL_WIDTH = 96  # base_column_size=(6*16)
CELL_HEIGHT = 20  # lumino default row height
HEADER_HEIGHT = 20  # lumino default header height

# Empirical offsets measured at 1920x800 window size (set_window_size).
# lx of col 1 centre = 108, ly of row 1 centre = 36.
# TODO: measure dynamically at test start to support any screen size.
GRID_COL1_LX = 108
GRID_ROW1_LY = 36

# Directory for grid state snapshots — colocated with step defs for visibility.
GRID_STATE_DIR = os.path.join(os.path.dirname(__file__), "step_defs")


def get_filldown_json(browser, timeout=5):
    """Read filldown flag column state from the #shift-cell-widget DOM element.

    ShiftCellWidget renders a hidden div with id='shift-cell-widget' and
    data-filldown set to a JSON dict of {col_name: [bool, ...]} written by
    Python's _write_filldown_json() after every _on_move and _on_cell_changed.

    Returns the parsed dict, or raises RuntimeError on timeout.
    """
    import json
    import time as _time

    deadline = _time.time() + timeout
    while _time.time() < deadline:
        raw = browser.execute_script(
            "return document.getElementById('shift-cell-widget')?.dataset?.filldown;"
        )
        if raw and raw != "{}":
            return json.loads(raw)
        _time.sleep(0.1)

    raise RuntimeError(
        f"get_filldown_json timed out after {timeout}s — "
        "#shift-cell-widget[data-filldown] not available or empty"
    )


def export_grid_state(browser, test_name):
    """Export current grid data to a CSV snapshot in tests/step_defs/.

    Executes grid.data.to_csv() in the Jupyter kernel via JS to capture
    the exact grid state at the end of a test scenario.

    File name: test_{test_name}_grid_state_after.csv
    Written to: tests/step_defs/ for visibility alongside the test code.
    """
    import time

    csv_path = os.path.join(GRID_STATE_DIR, f"test_{test_name}_grid_state_after.csv")
    script = (
        """
        (async () => {
            const sessions = window.jupyterapp?.serviceManager?.sessions;
            if (!sessions) return;
            const running = [...sessions.running()];
            if (!running.length) return;
            const kernel = running[0].kernel;
            if (!kernel) return;
            kernel.requestExecute({
                code: `grid.data.to_csv(r'"""
        + csv_path
        + """')`
            });
        })();
    """
    )
    browser.execute_script(script)
    time.sleep(0.5)


@pytest.fixture(scope="session")
def browser():
    """Open Firefox, run all notebook cells via the Run menu, wait for the grid."""
    options = Options()
    driver = Firefox(options=options)
    driver.set_window_size(1920, 800)
    driver.implicitly_wait(10)
    driver.get(JUPYTERLAB_URL)

    # Wait for JupyterLab to finish loading
    WebDriverWait(driver, 30).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "#jp-MainMenu"))
    )

    # Focus the notebook cell via JS (avoids stale element and intercepted click issues)
    WebDriverWait(driver, 30).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".jp-Cell"))
    )
    driver.execute_script("document.querySelector('.jp-Cell').click()")

    # Click the Run menu using ActionChains (lumino requires real mouse events)
    run_menu = WebDriverWait(driver, 30).until(
        EC.element_to_be_clickable(
            (By.XPATH, "//*[@id='jp-MainMenu']//li[.//div[text()='Run']]")
        )
    )
    ActionChains(driver).move_to_element(run_menu).click().perform()

    # Click "Run All Cells" - command is runmenu:run-all in this JupyterLab version
    run_all_cells = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, "#jp-mainmenu-run [data-command='runmenu:run-all']")
        )
    )
    ActionChains(driver).move_to_element(run_all_cells).pause(1).click().perform()
    driver.implicitly_wait(2)

    # Wait for the grid canvas to be present
    canvas = WebDriverWait(driver, 60).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ".lm-DataGrid-viewport canvas")
        )
    )

    # Scroll the grid into view and press Escape to exit grid cell edit mode
    driver.execute_script("arguments[0].scrollIntoView(true)", canvas)
    driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)

    # Inject a visible triangle + coordinate label that follows mousemove (debug aid)
    driver.execute_script("""
        var triangle = document.createElement('div');
        triangle.id = 'selenium-cursor';
        triangle.style.cssText = [
            'position: fixed',
            'width: 0',
            'height: 0',
            'border-left: 8px solid transparent',
            'border-right: 8px solid transparent',
            'border-bottom: 14px solid #555',
            'pointer-events: none',
            'z-index: 999999',
            'filter: drop-shadow(0px 0px 1px black)',
            'transform: translate(-50%, -50%) rotate(-22deg)',
            'transition: left 0.05s, top 0.05s'
        ].join(';');
        document.body.appendChild(triangle);

        var label = document.createElement('div');
        label.id = 'selenium-cursor-label';
        label.style.cssText = [
            'position: fixed',
            'pointer-events: none',
            'z-index: 999999',
            'font: 10px monospace',
            'color: black',
            'background: rgba(255,255,255,0.8)',
            'padding: 1px 3px',
            'border-radius: 2px',
            'white-space: nowrap'
        ].join(';');
        document.body.appendChild(label);

        var pauseTimer = null;
        var activeModifiers = [];

        document.addEventListener('mousemove', function(e) {
            triangle.style.left = e.clientX + 'px';
            triangle.style.top = e.clientY + 'px';
            label.style.left = (e.clientX + 12) + 'px';
            label.style.top = (e.clientY + 12) + 'px';
            var viewport = document.querySelector('.lm-DataGrid-viewport');
            var coords = '';
            if (viewport) {
                var r = viewport.getBoundingClientRect();
                var lx = Math.round(e.clientX - r.left);
                var ly = Math.round(e.clientY - r.top);
                coords = ' lx=' + lx + ' ly=' + ly;
            }

            var mods = activeModifiers.length ? ' [' + activeModifiers.join('+') + ']' : '';
            label.textContent = 'x=' + e.clientX + ' y=' + e.clientY + coords + mods;

            // Clear pause indicator and restart pause timer
            if (pauseTimer) clearTimeout(pauseTimer);
            pauseTimer = setTimeout(function() {
                label.textContent += ' [pause]';
            }, 300);
        });

        document.addEventListener('mousedown', function(e) {
            label.textContent += ' [click]';
        }, true);

        var modMap = {'Control':'Ctrl','Shift':'Shift','Alt':'Alt','Meta':'Meta'};
        var keyMap = {
            'ArrowLeft':'\u2190','ArrowRight':'\u2192','ArrowUp':'\u2191','ArrowDown':'\u2193',
            'F2':'F2','Escape':'Esc','Delete':'Del','Enter':'\u21b5','Tab':'Tab'
        };

        document.addEventListener('keydown', function(e) {
            if (modMap[e.key]) {
                if (activeModifiers.indexOf(modMap[e.key]) === -1)
                    activeModifiers.push(modMap[e.key]);
            }
            // Show modifier+key combo in label immediately
            var keyLabel = keyMap[e.key] || (modMap[e.key] ? '' : e.key);
            var mods = activeModifiers.join('+');
            var combo = mods && keyLabel ? mods + '+' + keyLabel :
                        mods ? mods : keyLabel;
            if (combo)
                label.textContent = label.textContent.replace(/ \\[.*?\\]$/, '') + ' [' + combo + ']';
        }, true);
        document.addEventListener('keyup', function(e) {
            if (modMap[e.key]) {
                activeModifiers = activeModifiers.filter(function(m) { return m !== modMap[e.key]; });
                label.textContent = label.textContent.replace(/ \\[.*?\\]$/, '');
            }
        }, true);
    """)

    yield driver
    driver.quit()


# Note: GRID_COL1_LX and GRID_ROW1_LY are defined at module top.
# lx of col 1 centre = 108 (measured: row_header + padding + CELL_WIDTH/2)
# ly of row 1 centre = 36 (measured: HEADER_HEIGHT + CELL_HEIGHT/2 + padding)


def grid_cell_offset(canvas, col, row):
    """Return (x, y) centre-relative offset for move_to_element_with_offset.

    col and row are 1-based.
    move_to_element_with_offset measures from the element centre, so we
    subtract half the canvas dimensions to convert from top-left-relative.

    Offsets GRID_COL1_LX and GRID_ROW1_LY are empirically measured at
    1920x800 window size. See TODO above.
    """
    tl_x = GRID_COL1_LX + CELL_WIDTH * (col - 1)
    tl_y = GRID_ROW1_LY + CELL_HEIGHT * (row - 1)
    cx = tl_x - canvas.size["width"] / 2
    cy = tl_y - canvas.size["height"] / 2
    return cx, cy
