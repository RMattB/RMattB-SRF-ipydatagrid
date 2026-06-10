"""Notebook tests using testbook - tests live here, not in notebook metadata."""

from testbook import testbook

NOTEBOOK = "notebook.ipynb"


@testbook(NOTEBOOK, execute=True)
def test_grid_loads(tb):
    """Verify the notebook executes without error and grid is created."""
    assert tb.value("grid is not None")


@testbook(NOTEBOOK, execute=True)
def test_dataframe_loads(tb):
    """Verify sample data loads with expected user-facing columns.

    Checks that all expected columns are present as a subset — df also
    contains internal filldown flag and cleared columns (_*_filled, _*_cleared)
    which are hidden in the grid and not part of the user-facing schema.
    """
    columns = tb.value("list(df.columns)")
    expected = [
        "category",
        "subcategory",
        "sub-subcategory",
        "item or task",
        "supplier",
        "each",
        "qty",
        "extended",
        "shipping",
        "urgency",
        "importance",
        "how/sop",
        "why/rationale",
        "notes 1 label",
        "notes 1 value",
        "notes 2 label",
        "notes 2 value",
        "notes 3 label",
        "notes 3 value",
        "modified",
    ]
    assert all(col in columns for col in expected), (
        f"Missing columns: {[c for c in expected if c not in columns]}"
    )


@testbook(NOTEBOOK, execute=True)
def test_dataframe_has_data(tb):
    """Verify sample data has rows."""
    assert tb.value("len(df)") > 0


@testbook(NOTEBOOK, execute=True)
def test_row_1_category(tb):
    """Verify row 1 category value matches sample data."""
    assert tb.value("df.iloc[0]['category']") == "duck meat"


@testbook(NOTEBOOK, execute=True)
def test_row_1_item(tb):
    """Verify row 1 item or task value matches sample data."""
    assert tb.value("df.iloc[0]['item or task']") == "hatching eggs"


@testbook(NOTEBOOK, execute=True)
def test_row_1_notes_1(tb):
    """Verify row 1 notes 1 label and value."""
    assert tb.value("df.iloc[0]['notes 1 label']") == "sun"
    assert tb.value("df.iloc[0]['notes 1 value']") == "cloudy"


@testbook(NOTEBOOK, execute=True)
def test_row_1_notes_2(tb):
    """Verify row 1 notes 2 label and value."""
    assert tb.value("df.iloc[0]['notes 2 label']") == "temperature"
    assert tb.value("df.iloc[0]['notes 2 value']") == "freezing (<=32)"


@testbook(NOTEBOOK, execute=True)
def test_row_1_notes_3(tb):
    """Verify row 1 notes 3 label and value."""
    assert tb.value("df.iloc[0]['notes 3 label']") == "humidity"
    assert tb.value("df.iloc[0]['notes 3 value']") == "low"
