"""Notebook tests using testbook - tests live here, not in notebook metadata."""

from testbook import testbook

NOTEBOOK = "notebook.ipynb"


@testbook(NOTEBOOK, execute=True)
def test_grid_loads(tb):
    """Verify the notebook executes without error and grid is created."""
    assert tb.value("grid is not None")


@testbook(NOTEBOOK, execute=True)
def test_dataframe_loads(tb):
    """Verify sample data loads with expected columns."""
    columns = tb.value("list(df.columns)")
    expected = [
        "category",
        "subcategory",
        "sub-subcategory",
        "item or task",
        "supplier",
        "each",
        "qty",
        "ext",
        "shipping",
        "notes",
        "urgency",
        "importance",
        "sop",
    ]
    assert columns == expected


@testbook(NOTEBOOK, execute=True)
def test_dataframe_has_data(tb):
    """Verify sample data has rows."""
    assert tb.value("len(df)") > 0


@testbook(NOTEBOOK, execute=True)
def test_row_2_category(tb):
    """Verify row 2 category value matches sample data."""
    assert tb.value("df.iloc[0]['category']") == "example"


@testbook(NOTEBOOK, execute=True)
def test_row_2_item(tb):
    """Verify row 2 item or task value matches sample data."""
    assert tb.value("df.iloc[0]['item or task']") == "cover fence berms with barrier"
