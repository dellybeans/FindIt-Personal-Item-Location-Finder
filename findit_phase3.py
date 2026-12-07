"""FindIt – Personal Item Location Finder | Phase 3 Gradio application.

Run with: python -m pip install gradio && python findit_phase3.py
Inventory is stored in findit_inventory.json beside this script.
"""
from pathlib import Path
import json
import difflib
import gradio as gr

DATA_FILE = Path(__file__).with_name("findit_inventory.json")


class StoredItem:
    """Represents one personal item and its manually recorded location."""
    def __init__(self, name, room, location, notes=""):
        self.name = str(name).strip()
        self.room = str(room).strip()
        self.location = str(location).strip()
        self.notes = str(notes or "").strip()

    def to_dict(self):
        return {
            "name": self.name,
            "room": self.room,
            "location": self.location,
            "notes": self.notes,
        }


def load_inventory():
    """Read saved item records from the JSON file."""
    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            raise ValueError("Inventory file must contain a list of items.")
        items = []
        for record in data:
            if isinstance(record, dict):
                item = StoredItem(
                    record.get("name", ""), record.get("room", ""),
                    record.get("location", ""), record.get("notes", "")
                )
                if item.name and item.room and item.location:
                    items.append(item)
        return items
    except (json.JSONDecodeError, OSError, ValueError) as error:
        raise RuntimeError(f"Could not load inventory: {error}") from error


def save_inventory(items):
    """Save all inventory records to a JSON file."""
    temporary_file = DATA_FILE.with_suffix(".tmp")
    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump([item.to_dict() for item in items], file, indent=4, ensure_ascii=False)
    temporary_file.replace(DATA_FILE)


def validate_required(*values):
    if any(not str(value or "").strip() for value in values):
        raise ValueError("Please complete all required fields.")


def find_exact(items, name):
    return next((item for item in items if item.name.casefold() == name.strip().casefold()), None)


def find_close(items, name):
    names = [item.name for item in items]
    matches = difflib.get_close_matches(name.strip(), names, n=1, cutoff=0.6)
    return find_exact(items, matches[0]) if matches else None


def inventory_table(items):
    return [[item.name, item.room, item.location, item.notes] for item in items]


def add_item(name, room, location, notes):
    try:
        validate_required(name, room, location)
        items = load_inventory()
        if find_exact(items, name):
            return "An item with this name already exists. Use Update Location if it has moved.", inventory_table(items)
        items.append(StoredItem(name, room, location, notes))
        save_inventory(items)
        return f"Added **{name.strip()}** and saved it to the inventory.", inventory_table(items)
    except (ValueError, RuntimeError, OSError) as error:
        try:
            current = inventory_table(load_inventory())
        except Exception:
            current = []
        return f"Error: {error}", current


def search_item(query):
    try:
        validate_required(query)
        items = load_inventory()
        matches = [item for item in items if query.strip().casefold() in item.name.casefold()]
        if not matches:
            return "No matching item was found.", []
        rows = inventory_table(matches)
        message = "\n".join(
            f"**{item.name}** — {item.room} → {item.location}" + (f" | Notes: {item.notes}" if item.notes else "")
            for item in matches
        )
        return message, rows
    except (ValueError, RuntimeError, OSError) as error:
        return f"Error: {error}", []


def update_item(name, new_room, new_location, confirm_suggestion):
    try:
        validate_required(name, new_room, new_location)
        items = load_inventory()
        item = find_exact(items, name)
        if item is None:
            item = find_close(items, name)
            if item is None:
                return "No exact or close item match was found. Nothing was changed.", inventory_table(items)
            if not confirm_suggestion:
                return f"Did you mean **{item.name}**? Tick the confirmation box and press Update again.", inventory_table(items)
        item.room = new_room.strip()
        item.location = new_location.strip()
        save_inventory(items)
        return f"Updated **{item.name}** and saved the new location.", inventory_table(items)
    except (ValueError, RuntimeError, OSError) as error:
        try:
            current = inventory_table(load_inventory())
        except Exception:
            current = []
        return f"Error: {error}", current


def remove_item(name, confirm_suggestion):
    try:
        validate_required(name)
        items = load_inventory()
        item = find_exact(items, name)
        if item is None:
            item = find_close(items, name)
            if item is None:
                return "No exact or close item match was found. Nothing was removed.", inventory_table(items)
            if not confirm_suggestion:
                return f"Did you mean **{item.name}**? Tick the confirmation box and press Remove again.", inventory_table(items)
        items.remove(item)
        save_inventory(items)
        return f"Removed **{item.name}** and saved the inventory.", inventory_table(items)
    except (ValueError, RuntimeError, OSError) as error:
        try:
            current = inventory_table(load_inventory())
        except Exception:
            current = []
        return f"Error: {error}", current


def view_inventory():
    try:
        items = load_inventory()
        return f"Inventory contains **{len(items)}** item(s).", inventory_table(items)
    except (RuntimeError, OSError) as error:
        return f"Error: {error}", []


def save_now():
    try:
        items = load_inventory()
        save_inventory(items)
        return f"Saved **{len(items)}** item(s) to `{DATA_FILE.name}`."
    except (RuntimeError, OSError) as error:
        return f"Save failed: {error}"


def reload_inventory():
    try:
        items = load_inventory()
        return f"Reloaded **{len(items)}** item(s) from `{DATA_FILE.name}`.", inventory_table(items)
    except (RuntimeError, OSError) as error:
        return f"Reload failed: {error}", []


with gr.Blocks(title="FindIt – Personal Item Location Finder") as demo:
    gr.Markdown("# FindIt – Personal Item Location Finder\nRecord where your belongings are stored, find them later, and keep your inventory saved between sessions.")
    gr.Markdown("**Storage:** `findit_inventory.json` · Changes are saved automatically after adding, updating or removing an item.")

    with gr.Tab("Add Item"):
        gr.Markdown("### Add a belonging")
        with gr.Row():
            add_name = gr.Textbox(label="Item name *", placeholder="e.g. Passport")
            add_room = gr.Textbox(label="Room / area *", placeholder="e.g. Bedroom")
        add_location = gr.Textbox(label="Specific location *", placeholder="e.g. Top drawer → Blue folder")
        add_notes = gr.Textbox(label="Notes (optional)", placeholder="e.g. Keep with travel documents")
        add_button = gr.Button("Add Item", variant="primary")
        add_status = gr.Markdown()
        add_table = gr.Dataframe(headers=["Item", "Room / Area", "Specific Location", "Notes"], interactive=False, label="Current inventory")
        add_button.click(add_item, [add_name, add_room, add_location, add_notes], [add_status, add_table])

    with gr.Tab("Search Item"):
        gr.Markdown("### Find an item by its full or partial name")
        search_name = gr.Textbox(label="Item name or keyword", placeholder="e.g. pass")
        search_button = gr.Button("Search", variant="primary")
        search_status = gr.Markdown()
        search_table = gr.Dataframe(headers=["Item", "Room / Area", "Specific Location", "Notes"], interactive=False, label="Search results")
        search_button.click(search_item, search_name, [search_status, search_table])

    with gr.Tab("Update Location"):
        gr.Markdown("### Update where an item is stored\nIf a name contains a typo, FindIt suggests the closest match. Confirm it before the change is made.")
        update_name = gr.Textbox(label="Existing item name", placeholder="e.g. NOL Card")
        with gr.Row():
            update_room = gr.Textbox(label="New room / area *")
            update_location = gr.Textbox(label="New specific location *")
        update_confirm = gr.Checkbox(label="I confirm the suggested item name, if one is shown.")
        update_button = gr.Button("Update Location", variant="primary")
        update_status = gr.Markdown()
        update_table = gr.Dataframe(headers=["Item", "Room / Area", "Specific Location", "Notes"], interactive=False, label="Current inventory")
        update_button.click(update_item, [update_name, update_room, update_location, update_confirm], [update_status, update_table])

    with gr.Tab("Remove Item"):
        gr.Markdown("### Remove an item from your inventory\nA close spelling suggestion must be confirmed before removal.")
        remove_name = gr.Textbox(label="Item name", placeholder="e.g. Passport")
        remove_confirm = gr.Checkbox(label="I confirm the suggested item name, if one is shown.")
        remove_button = gr.Button("Remove Item", variant="stop")
        remove_status = gr.Markdown()
        remove_table = gr.Dataframe(headers=["Item", "Room / Area", "Specific Location", "Notes"], interactive=False, label="Current inventory")
        remove_button.click(remove_item, [remove_name, remove_confirm], [remove_status, remove_table])

    with gr.Tab("View & Save"):
        gr.Markdown("### Saved inventory")
        with gr.Row():
            view_button = gr.Button("View Inventory")
            save_button = gr.Button("Save Inventory", variant="primary")
            reload_button = gr.Button("Reload Saved Inventory")
        storage_status = gr.Markdown()
        inventory_table_output = gr.Dataframe(headers=["Item", "Room / Area", "Specific Location", "Notes"], interactive=False, label="All items")
        view_button.click(view_inventory, outputs=[storage_status, inventory_table_output])
        save_button.click(save_now, outputs=storage_status)
        reload_button.click(reload_inventory, outputs=[storage_status, inventory_table_output])

    gr.Markdown("---\n*FindIt stores manually entered locations. Update an item's record whenever you move it.*")

if __name__ == "__main__":
    # Load once at startup so a missing/corrupt file is reported clearly before launch.
    try:
        load_inventory()
    except RuntimeError as error:
        print(error)
        raise SystemExit(1)
    demo.launch(theme=gr.themes.Soft())
