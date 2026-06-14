"""Shared pytest fixtures for behavioral tests."""

import os
import time as _time

import pytest


def pytest_collection_modifyitems(items):
    """Skip any test marked @ignore (via Gherkin tag or pytest.mark.ignore)."""
    for item in items:
        if item.get_closest_marker("ignore"):
            item.add_marker(pytest.mark.skip(reason="marked @ignore"))


# Selenium imports are intentionally below pytest_collection_modifyitems so that
# the @ignore marker hook works even if selenium is not installed (e.g. during
# make test-notebook which does not need a browser).
from selenium.webdriver import Firefox  # noqa: E402
from selenium.webdriver.common.action_chains import ActionChains  # noqa: E402
from selenium.webdriver.common.by import By  # noqa: E402
from selenium.webdriver.common.keys import Keys  # noqa: E402
from selenium.webdriver.firefox.options import Options  # noqa: E402
from selenium.webdriver.support import expected_conditions as EC  # noqa: E402
from selenium.webdriver.support.ui import WebDriverWait  # noqa: E402

JUPYTERLAB_URL = "http://localhost:8888/lab/workspaces/auto-t/tree/notebook.ipynb"

# Directory for grid state snapshots — colocated with step defs for visibility.
GRID_STATE_DIR = os.path.join(os.path.dirname(__file__), "step_defs")


def get_filldown_json(browser, timeout=5):
    """Read filldown flag column state from the #shift-grid-cell-widget DOM element.

    ShiftCellWidget renders a hidden div with id='shift-grid-cell-widget' and
    data-filldown set to a JSON dict of {col_name: [bool, ...]} written by
    Python's _write_filldown_json() after every _on_move and _on_cell_changed.

    Returns the parsed dict, or raises RuntimeError on timeout.
    """
    import json
    import time as _time

    deadline = _time.time() + timeout
    while _time.time() < deadline:
        raw = browser.execute_script(
            "return document.getElementById('shift-grid-cell-widget')?.dataset?.filldown;"
        )
        if raw and raw != "{}":
            return json.loads(raw)
        _time.sleep(0.1)

    raise RuntimeError(
        f"get_filldown_json timed out after {timeout}s — "
        "#shift-grid-cell-widget[data-filldown] not available or empty"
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


def nav_to_grid_cell(browser, col, row):
    """Navigate to (col, row) using only keyboard — immune to column-width changes.

    Focuses the viewport via JS (safe even when a notebook cell has focus after
    Run All Cells), closes any open editor with Escape, then uses Ctrl+Left +
    Ctrl+Up to jump to the top-left anchor (col 1, row 1), then arrows
    right/down to the target. col and row are 1-based.
    """
    # Focus the viewport directly via JS so Escape goes to lumino, not JupyterLab.
    browser.execute_script(
        "const vp = document.querySelector('.lm-DataGrid-viewport'); if (vp) vp.focus();"
    )
    _time.sleep(0.05)
    # Escape closes any open editor without blurring the viewport.
    ActionChains(browser).send_keys(Keys.ESCAPE).perform()
    _time.sleep(0.05)
    # Jump to col 1, row 1 as a known anchor.
    ActionChains(browser).key_down(Keys.CONTROL).send_keys(Keys.ARROW_LEFT).key_up(
        Keys.CONTROL
    ).perform()
    _time.sleep(0.05)
    ActionChains(browser).key_down(Keys.CONTROL).send_keys(Keys.ARROW_UP).key_up(
        Keys.CONTROL
    ).perform()
    _time.sleep(0.1)
    # Arrow right to target column.
    for _ in range(col - 1):
        ActionChains(browser).send_keys(Keys.ARROW_RIGHT).perform()
        _time.sleep(0.04)
    # Arrow down to target row.
    for _ in range(row - 1):
        ActionChains(browser).send_keys(Keys.ARROW_DOWN).perform()
        _time.sleep(0.04)
