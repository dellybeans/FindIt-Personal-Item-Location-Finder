import json
import os
import difflib

FILE_NAME = "findit_inventory.json"


class StoredItem:
    def __init__(self, name, room, location, notes=""):
        self.name = name.strip()
        self.room = room.strip()
        self.location = location.strip()
        self.notes = notes.strip()

    def to_dict(self):
        return {"name": self.name, "room": self.room, "location": self.location, "notes": self.notes}


def load_inventory():
    if not os.path.exists(FILE_NAME):
        return []
    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        print("Could not read saved inventory. Starting empty.")
        return []


def save_inventory(items):
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(items, file, indent=4)


def add_item(items):
    name = input("Item name: ").strip()
    room = input("Room/area: ").strip()
    location = input("Specific location: ").strip()
    notes = input("Notes (optional): ").strip()
    if not name or not room or not location:
        raise ValueError("Name, room and location cannot be blank.")
    items.append(StoredItem(name, room, location, notes).to_dict())
    save_inventory(items)
    print("Item added successfully.")


def search_item(items):
    keyword = input("Enter an item name to search: ").strip().lower()
    if not keyword:
        print("Search cannot be blank.")
        return
    matches = [item for item in items if keyword in item["name"].lower()]
    if matches:
        for item in matches:
            print(f'{item["name"]} — {item["room"]} → {item["location"]}')
            if item["notes"]:
                print("Notes:", item["notes"])
    else:
        print("Item not found.")



def find_closest_item(items, typed_name, cutoff=0.5):
    """Return only the single closest item name, if it is similar enough."""
    if not items:
        return None

    names = [item["name"] for item in items]
    matches = difflib.get_close_matches(
        typed_name.lower(), [name.lower() for name in names], n=1, cutoff=cutoff
    )
    if not matches:
        return None

    matched_name = matches[0]
    for item in items:
        if item["name"].lower() == matched_name:
            return item
    return None


def choose_item(items, typed_name):
    item = find_closest_item(items, typed_name) 
    if item is None:
        print("No close match found.")
        return None

    print(f'\nDid you mean "{item["name"]}"?')
    while True:
        confirmation = input("Is this the item you meant? (y/n): ").strip().lower()
        if confirmation in ("y", "yes"):
            return item
        if confirmation in ("n", "no"):
            print("Selection cancelled. Please try entering the item name again.")
            return None
        print("Please enter y or n.")


def update_location(items):
    name = input("Item name to update: ").strip()
    if not name:
        print("Item name cannot be blank.")
        return

    item = choose_item(items, name)
    if item is None:
        return

    print(f'\nSelected item: {item["name"]}')
    print(f'Current location: {item["room"]} — {item["location"]}')
    room = input("New room/area: ").strip()
    location = input("New specific location: ").strip()
    if not room or not location:
        print("Room and location cannot be blank. No changes made.")
        return
    item["room"], item["location"] = room, location
    save_inventory(items)
    print("Location updated successfully!")

def view_items(items):
    if not items:
        print("Inventory is empty.")
        return
    for number, item in enumerate(items, start=1):
        print(f'{number}. {item["name"]} — {item["room"]} → {item["location"]}')
        if item["notes"]:
            print("   Notes:", item["notes"])


def remove_item(items):
    name = input("Item name to remove: ").strip()
    if not name:
        print("Item name cannot be blank.")
        return

    item = choose_item(items, name)
    if item is None:
        return

    print(f'\nSelected item: {item["name"]} — {item["room"]} → {item["location"]}')
    confirm = input("Are you sure you want to remove this item? (yes/no): ").strip().lower()
    if confirm in ("yes", "y"):
        items.remove(item)
        save_inventory(items)
        print("Item removed.")
    else:
        print("Removal cancelled.")

def main():
    items = load_inventory()
    while True:
        print("\\n--- FindIt: Personal Item Location Finder ---")
        print("1. Add item")
        print("2. Search item")
        print("3. Update location")
        print("4. View all items")
        print("5. Remove item")
        print("6. Exit")
        choice = input("Choose an option (1-6): ").strip()
        try:
            if choice == "1":
                add_item(items)
            elif choice == "2":
                search_item(items)
            elif choice == "3":
                update_location(items)
            elif choice == "4":
                view_items(items)
            elif choice == "5":
                remove_item(items)
            elif choice == "6":
                save_inventory(items)
                print("Inventory saved. Goodbye!")
                break
            else:
                print("Please choose a number from 1 to 6.")
        except ValueError as error:
            print("Invalid input:", error)
        except OSError as error:
            print("File error:", error)


if __name__ == "__main__":
    main()
