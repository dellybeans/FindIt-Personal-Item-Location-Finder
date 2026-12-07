# FindIt-Personal-Item-Location-Finder
# FindIt – Personal Item Location Finder

## Project Description
A Python application that allows users to record where their personal belongings are stored, search for items by name, update locations, and save their inventory in a JSON file.

## Requirements
- Python 3
- Gradio

## How to Run
1. Install Python.
2. Install Gradio using `pip install gradio`.
3. Run the application:

   `python findit_phase3.py`

4. Open the local Gradio link (`http://127.0.0.1:7860`) in your browser.
5. To open saved records after restarting, go to the **View & Save** tab and click **View Inventory** or **Reload Saved Inventory** (loaded from `findit_inventory.json`).

## Features
- Add items with room, specific location, and optional notes
- Search items by full or partial name
- Update item locations with typo-tolerant suggestions
- Remove items with confirmation
- Input validation and error handling
- Save and reload inventory records using JSON
