# 📷 PhotoReport — Photo Reporting App (Pythonista 3 / iOS)

A mobile application for creating structured photo reports directly from your iPhone.  
Developed to run in **Pythonista 3** on iOS.

---

## ✨ Features

- 📸 **Take photos** directly from the app with automatic numbering
- 🏷 **Watermark with date and time** on every shot
- 📁 **Structured storage** organized by objects and dates
- 🗂 **Database of objects** with task types (equipment, shooting points)
- 📦 **ZIP export** and sharing via standard iOS share sheet
- ✏️ **Edit date** on previously taken photos
- 🖼 **Gallery** to view and delete shots
- 📊 **Statistics** for photo reports count and size
- ⚙️ **Settings**: resolution, JPEG quality, date subfolders, UI language (RU/EN)

---

## 🗂 Structure

```
PhotoReport_Final/
├── main.py              # Entry point — run this in Pythonista
├── logic.py             # Photo processing, ZIP export, statistics
├── data.py              # DB class: object database management
├── i18n.py              # Localization (English and Russian UI strings)
├── settings.py          # CONFIG: theme, quality, paths
├── ui_shared.py         # Shared UI components (buttons, styles)
├── screen_main.py       # Main screen: list of objects
├── screen_work.py       # Shooting screen
├── screen_tasklist.py   # Task type selection screen
├── screen_gallery.py    # Object photo gallery
├── screen_editor.py     # Date editor on photos
├── screen_stats.py      # Statistics screen
├── screen_settings.py   # Settings screen
└── objects_db.json      # Objects and task types database
```

---

## 🚀 Installation and Launch

### Requirements
- **iOS** (iPhone / iPad)
- **Pythonista 3** ([App Store](https://apps.apple.com/app/pythonista-3/id1085978097))

### Installation
1. Copy the `PhotoReport_Final` folder to the **Documents** folder in Pythonista  
   (via iCloud Drive, AirDrop, or Pythonista's built-in browser)
2. Open **`main.py`** in Pythonista
3. Tap the ▶️ **Run** button

### Via iCloud Drive
Path on Mac/Windows:
```
iCloud Drive / Pythonista 3 / PhotoReport_Final /
```

---

## ⚙️ Object Configuration

Objects and task types are stored in **`objects_db.json`**.  
You can edit it manually or via the settings screen in the app.

File structure:
```json
{
  "objects": [
    {
      "name": "Object Name",
      "types": ["Task Type 1", "Task Type 2"]
    }
  ]
}
```

---

## 🔧 Configuration (`settings.py`)

| Parameter | Description |
|---|---|
| `JPEG_QUALITY` | JPEG quality (0–95) |
| `ROOT_FOLDER_NAME` | Name of the root folder for photos |
| `USE_DATE_SUBFOLDERS` | Create date subfolders |
| `FONT_SIZE` | Watermark font size |
| `THEME` | Color scheme (Classic iOS Dark) |

---

## 📋 Dependencies

All libraries are included in **Pythonista 3** by default:
- `ui` — native UI for iOS
- `PIL` (Pillow) — image processing
- `console` — system iOS dialogs
- `photos` — camera and gallery access

---

## ☕ Support

[![Boosty](https://img.shields.io/badge/Boosty-Support-orange?style=for-the-badge)](https://boosty.to/kjznnetx/donate)
[![TON](https://img.shields.io/badge/TON-Send-0098EA?style=for-the-badge&logo=telegram)](https://app.tonkeeper.com/transfer/UQCGEByMVxefI4hpLvoCOuvaS9EbDPC0d-wPzMCuBql9DFJW)

| Method | Link |
|---|---|
| 🚀 **Boosty** | [boosty.to/kjznnetx/donate](https://boosty.to/kjznnetx/donate) |
| 💎 **TON** | `UQCGEByMVxefI4hpLvoCOuvaS9EbDPC0d-wPzMCuBql9DFJW` |

---

## 📝 License

Private project. All rights reserved.
