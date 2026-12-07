# FindIt – Personal Item Location Finder

> **Course:** Introduction to Python Programming (`DBTE7556`) — CA4 Project  
> **Program:** Bachelor of Computer Applications (BCA), Year 1 (Fall 2026, AY 2026–2027)  
> **University:** Symbiosis International University, Dubai  
> **Instructor:** Dr. C. Komathi Jeyakaran  
> **Student:** Delin Joseph (`PRN: 26030323011`)

---

## Overview

People frequently misplace important everyday belongings (such as a Passport, Emirates ID, NOL Card, Student ID, House Keys, or Driving Licence) and waste time searching for them. **FindIt** is a lightweight Python + Gradio application that lets users record where each belonging is stored, search by full or partial name, update locations with typo-tolerant matching, remove items safely, and persist the inventory automatically to a local JSON file (`findit_inventory.json`).

---

## Features

| Tab / Feature | Description |
| :--- | :--- |
| **Add Item** | Records an item name, room/area, specific location, and optional notes. Validates required fields (`ValueError`), blocks case-insensitive duplicates, and saves immediately. |
| **Search Item** | Performs case-insensitive partial keyword matching (e.g., `"pass"` finds `"Passport"`) and renders results in both formatted text and a table. |
| **Update Location** | Updates an item's room and specific location. If the entered name has a typo, `difflib.get_close_matches` (`cutoff=0.6`) suggests the closest match and requires explicit checkbox confirmation before modifying the record. |
| **Remove Item** | Removes an item from the inventory with exact matching or confirmed typo-tolerant matching, then persists the updated list. |
| **View & Save** | Displays all stored items, allows manual saving, and reloads saved records directly from `findit_inventory.json`. |
| **Atomic JSON Storage** | Writes updates to a temporary file (`findit_inventory.tmp`) and atomically replaces `findit_inventory.json` to prevent file corruption. |

---

## Required Packages

- **Python 3.10+** (tested on Python 3.11 & 3.12)
- **`gradio`** (web interface)
- **`pytest`** *(optional, for running the automated verification suite)*
- Standard library modules used (no extra installation needed): `json`, `difflib`, `pathlib`, `os`

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Or install Gradio directly:

```bash
python -m pip install gradio
```

---

## How to Launch the Application

### 1. Run the Gradio Web App (Phase 3 / Final Version)

```bash
python findit_phase3.py
```

1. Wait for the terminal to display:
   ```text
   Running on local URL:  http://127.0.0.1:7860
   ```
2. Open **http://127.0.0.1:7860** in your web browser.

### 2. How to Open & Retrieve a Saved Record (Persistence Check)

1. Add or update an item in the **Add Item** or **Update Location** tab — changes are saved automatically to `findit_inventory.json`.
2. Stop the application in the terminal using `Ctrl + C`.
3. Restart the application:
   ```bash
   python findit_phase3.py
   ```
4. Reopen **http://127.0.0.1:7860**, open the **View & Save** tab, and click **View Inventory** or **Reload Saved Inventory**.
5. All previously saved items (including the sample 6-record inventory in `findit_inventory.json`) are retrieved and displayed in the table. You can also search for any saved record immediately in the **Search Item** tab.

### 3. Run the Phase 2 Console Version *(Optional)*

```bash
python "findIt_Phase-2_Delin Joseph.py"
```

---

## Running the Automated Test Suite

Run all 15 automated tests (covering normal inputs, boundary values, duplicate prevention, typo confirmation, blank-input `ValueError` handling + corrected retry, save/reload persistence, and corrupt JSON recovery):

```bash
python -m pytest test_findit.py -v
```

---

## Repository Structure

```text
.
├── findit_phase3.py                                       # Final Gradio web application (Phase 3/4)
├── findIt_Phase-2_Delin Joseph.py                         # Console CLI prototype (Phase 2)
├── findit_inventory.json                                  # Sample saved inventory (6 items)
├── test_findit.py                                         # Automated pytest verification suite (15 tests)
├── requirements.txt                                       # Required Python packages
├── README.md                                              # Project overview & run instructions
├── FindIt_Phase4_Final_Report_Delin_Joseph.docx           # Final Project Report (Word)
├── FindIt_Phase4_Final_Report_Delin_Joseph.pdf            # Final Project Report (PDF)
├── FindIt_Phase3-SCREENSHOT_EVIDENCE-Delin Joseph.pdf     # Phase 3 Gradio screenshot evidence
├── FindIt_Phase2-Delin Joseph.docx                        # Phase 2 implementation & testing report
└── FindIt_python CA4 assignment_phase1-Delin_Joseph.docx  # Phase 1 problem & requirements sheet
```

---

## Sample Saved Record (`findit_inventory.json`)

```json
{
    "name": "Passport",
    "room": "Bedroom",
    "location": "Wardrobe – top drawer, inside a document pouch",
    "notes": "Indian passport stored safely with important travel documents."
}
```
