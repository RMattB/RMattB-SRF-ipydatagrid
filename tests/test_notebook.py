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
        "urgency",
        "importance",
        "sop",
        "notes label 1",
        "notes value 1",
        "notes label 2",
        "notes value 2",
        "notes label 3",
        "notes value 3",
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


@testbook(NOTEBOOK, execute=True)
def test_row_2_notes_1(tb):
    """Verify row 2 notes label 1 and value 1."""
    assert tb.value("df.iloc[0]['notes label 1']") == "sun"
    assert tb.value("df.iloc[0]['notes value 1']") == "cloudy"


@testbook(NOTEBOOK, execute=True)
def test_row_2_notes_2(tb):
    """Verify row 2 notes label 2 and value 2."""
    assert tb.value("df.iloc[0]['notes label 2']") == "temp"
    assert tb.value("df.iloc[0]['notes value 2']") == "cold"


@testbook(NOTEBOOK, execute=True)
def test_row_2_notes_3(tb):
    """Verify row 2 notes label 3 and value 3."""
    assert tb.value("df.iloc[0]['notes label 3']") == "humidity"
    assert tb.value("df.iloc[0]['notes value 3']") == "low"
