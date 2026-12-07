"""Automated verification test suite for FindIt – Personal Item Location Finder (Phase 3/4).

Run with:
    python -m pytest test_findit.py -v
"""
import sys
import types
from pathlib import Path
import pytest


def _load_app_module():
    """Import findit_phase3, using a lightweight Gradio stub if gradio is not installed."""
    if "findit_phase3" in sys.modules:
        return sys.modules["findit_phase3"]
    try:
        import findit_phase3  # noqa: F401
        return sys.modules["findit_phase3"]
    except ImportError:
        class _Dummy:
            def __init__(self, *args, **kwargs):
                pass

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc_val, exc_tb):
                return False

            def click(self, *args, **kwargs):
                pass

            def launch(self, *args, **kwargs):
                pass

        gr_stub = types.ModuleType("gradio")
        for attr in ("Blocks", "Markdown", "Tab", "Row", "Textbox", "Button", "Dataframe", "Checkbox"):
            setattr(gr_stub, attr, _Dummy)
        gr_stub.themes = types.SimpleNamespace(Soft=lambda: None)
        sys.modules["gradio"] = gr_stub
        import findit_phase3  # noqa: F401
        return sys.modules["findit_phase3"]


app = _load_app_module()


@pytest.fixture
def isolated_inventory(tmp_path, monkeypatch):
    """Redirect DATA_FILE to a temporary directory so real findit_inventory.json is untouched."""
    temp_file = tmp_path / "findit_inventory.json"
    monkeypatch.setattr(app, "DATA_FILE", temp_file)
    return temp_file


def test_real_saved_inventory_loads_cleanly():
    """Verify the saved sample file findit_inventory.json parses into valid StoredItem objects."""
    real_path = Path(app.__file__).with_name("findit_inventory.json")
    assert real_path.exists(), "findit_inventory.json must exist beside findit_phase3.py"
    items = app.load_inventory()
    assert len(items) == 6
    names = [item.name for item in items]
    assert "Passport" in names
    assert "Driving licence" in names


def test_t01_add_valid_item_with_notes(isolated_inventory):
    msg, rows = app.add_item(
        "Passport",
        "Bedroom",
        "Wardrobe – top drawer, inside a document pouch",
        "Indian passport stored safely with important travel documents.",
    )
    assert msg == "Added **Passport** and saved it to the inventory."
    assert len(rows) == 1
    assert rows[0][0] == "Passport"
    assert isolated_inventory.exists()


def test_t02_boundary_add_item_with_blank_optional_notes(isolated_inventory):
    msg, rows = app.add_item("NOL Card", "Living Room", "Wallet – front card slot", "")
    assert msg == "Added **NOL Card** and saved it to the inventory."
    assert len(rows) == 1
    assert rows[0][3] == ""


def test_t03_and_t04_invalid_blank_name_handled_then_corrected_retry(isolated_inventory):
    # Pre-seed one valid item
    app.add_item("Passport", "Bedroom", "Wardrobe – top drawer", "Travel doc")

    # T03: Invalid input — blank required Item name triggers ValueError inside validate_required()
    err_msg, err_rows = app.add_item("", "Bedroom", "Wardrobe – top drawer", "Important personal document")
    assert err_msg == "Error: Please complete all required fields."
    assert len(err_rows) == 1  # Inventory unchanged

    # T04: Corrected input — retry with "Driving licence" succeeds and saves
    ok_msg, ok_rows = app.add_item("Driving licence", "Bedroom", "Wardrobe – top drawer", "Important personal document")
    assert ok_msg == "Added **Driving licence** and saved it to the inventory."
    assert len(ok_rows) == 2
    assert ok_rows[1][0] == "Driving licence"


def test_t05_boundary_whitespace_only_required_field(isolated_inventory):
    msg, rows = app.add_item("Charger", "Study Room", "   ", "")
    assert msg == "Error: Please complete all required fields."
    assert rows == []


def test_t06_boundary_duplicate_item_name_case_insensitive(isolated_inventory):
    app.add_item("Passport", "Bedroom", "Top drawer", "")
    msg, rows = app.add_item("passport", "Study Room", "Desk drawer", "")
    assert msg == "An item with this name already exists. Use Update Location if it has moved."
    assert len(rows) == 1


def test_t07_search_partial_case_insensitive(isolated_inventory):
    app.add_item("Passport", "Bedroom", "Wardrobe – top drawer", "Travel doc")
    app.add_item("NOL Card", "Living Room", "Wallet", "")
    msg, rows = app.search_item("pass")
    assert "**Passport**" in msg
    assert len(rows) == 1
    assert rows[0][0] == "Passport"


def test_t08_search_no_match(isolated_inventory):
    app.add_item("Passport", "Bedroom", "Top drawer", "")
    msg, rows = app.search_item("umbrella")
    assert msg == "No matching item was found."
    assert rows == []


def test_t09_search_blank_query_handled(isolated_inventory):
    msg, rows = app.search_item("   ")
    assert msg == "Error: Please complete all required fields."
    assert rows == []


def test_t10_update_exact_name(isolated_inventory):
    app.add_item("Passport", "Bedroom", "Top drawer", "")
    msg, rows = app.update_item("Passport", "Study Room", "Safe box – shelf 1", False)
    assert msg == "Updated **Passport** and saved the new location."
    assert rows[0][1] == "Study Room"
    assert rows[0][2] == "Safe box – shelf 1"


def test_t11_and_t12_update_typo_unconfirmed_then_confirmed(isolated_inventory):
    app.add_item("NOL Card", "Living Room", "Wallet – front card slot", "")

    # T11: Unconfirmed typo does NOT modify the inventory
    msg_unconf, rows_unconf = app.update_item("NOL Crd", "Bedroom", "Nightstand drawer", False)
    assert msg_unconf == "Did you mean **NOL Card**? Tick the confirmation box and press Update again."
    assert rows_unconf[0][1] == "Living Room"

    # T12: Confirmed typo updates and saves the matched item
    msg_conf, rows_conf = app.update_item("NOL Crd", "Bedroom", "Nightstand drawer", True)
    assert msg_conf == "Updated **NOL Card** and saved the new location."
    assert rows_conf[0][1] == "Bedroom"
    assert rows_conf[0][2] == "Nightstand drawer"


def test_t13_update_unrelated_name_rejected(isolated_inventory):
    app.add_item("Passport", "Bedroom", "Top drawer", "")
    msg, rows = app.update_item("asdfghj", "Kitchen", "Shelf", True)
    assert msg == "No exact or close item match was found. Nothing was changed."
    assert rows[0][1] == "Bedroom"


def test_t14_and_t15_remove_typo_unconfirmed_then_confirmed(isolated_inventory):
    app.add_item("Passport", "Bedroom", "Top drawer", "")

    # T14: Unconfirmed typo cancels deletion
    msg_unconf, rows_unconf = app.remove_item("Passprt", False)
    assert msg_unconf == "Did you mean **Passport**? Tick the confirmation box and press Remove again."
    assert len(rows_unconf) == 1

    # T15: Confirmed typo removes item and saves
    msg_conf, rows_conf = app.remove_item("Passprt", True)
    assert msg_conf == "Removed **Passport** and saved the inventory."
    assert rows_conf == []


def test_t16_save_and_reload_persistence_across_restart(isolated_inventory):
    app.add_item("Emirates ID", "Study Room", "Blue document folder – second compartment", "Original ID")
    save_msg = app.save_now()
    assert save_msg == "Saved **1** item(s) to `findit_inventory.json`."

    # Simulate application restart by reloading directly from disk
    reload_msg, rows = app.reload_inventory()
    assert reload_msg == "Reloaded **1** item(s) from `findit_inventory.json`."
    assert rows == [["Emirates ID", "Study Room", "Blue document folder – second compartment", "Original ID"]]


def test_t17_corrupt_json_file_handled_gracefully(isolated_inventory):
    isolated_inventory.write_text("{corrupt json", encoding="utf-8")
    msg, rows = app.view_inventory()
    assert msg.startswith("Error: Could not load inventory:")
    assert rows == []
