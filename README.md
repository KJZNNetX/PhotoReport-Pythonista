# 📷 PhotoReport — Приложение для фотоотчётов (Pythonista 3 / iOS)

*Read this in [English](README_EN.md)*

Мобильное приложение для создания структурированных фотоотчётов прямо с iPhone.  
Разработано для работы в **Pythonista 3** на iOS.

---

## ✨ Возможности

- 📸 **Съёмка фото** прямо из приложения с автоматической нумерацией
- 🏷 **Водяной знак с датой и временем** на каждом снимке
- 📁 **Структурированное хранение** по объектам и датам
- 🗂 **База объектов** с типами работ (оборудование, точки съёмки)
- 📦 **ZIP-экспорт** и отправка через стандартный диалог iOS
- ✏️ **Редактирование даты** на уже сделанных фото
- 🖼 **Галерея** с просмотром и удалением снимков
- 📊 **Статистика** по количеству и размеру фотоотчётов
- ⚙️ **Настройки**: разрешение, качество JPEG, подпапки по датам

---

## 🗂 Структура

```
PhotoReport_Final/
├── main.py              # Точка входа — запускать в Pythonista
├── logic.py             # Обработка фото, ZIP-экспорт, статистика
├── data.py              # Класс DB: работа с базой объектов
├── settings.py          # CONFIG: тема, качество, пути
├── ui_shared.py         # Общие UI-компоненты (кнопки, стили)
├── screen_main.py       # Главный экран: список объектов
├── screen_work.py       # Экран съёмки
├── screen_tasklist.py   # Экран выбора типа работы
├── screen_gallery.py    # Галерея фото объекта
├── screen_editor.py     # Редактор даты на фото
├── screen_stats.py      # Экран статистики
├── screen_settings.py   # Экран настроек
└── objects_db.json      # База объектов и типов работ
```

---

## 🚀 Установка и запуск

### Требования
- **iOS** (iPhone / iPad)
- **Pythonista 3** ([App Store](https://apps.apple.com/app/pythonista-3/id1085978097))

### Установка
1. Скопируйте папку `PhotoReport_Final` в папку **Documents** Pythonista  
   (через iCloud Drive, AirDrop или встроенный браузер Pythonista)
2. Откройте **`main.py`** в Pythonista
3. Нажмите ▶️ **Run**

### Через iCloud Drive
Путь на Mac/Windows:
```
iCloud Drive / Pythonista 3 / PhotoReport_Final /
```

---

## ⚙️ Настройка объектов

Объекты и типы работ хранятся в **`objects_db.json`**.  
Вы можете редактировать его вручную или через экран настроек в приложении.

Структура файла:
```json
{
  "objects": [
    {
      "name": "Название объекта",
      "types": ["Тип работы 1", "Тип работы 2"]
    }
  ]
}
```

---

## 🔧 Конфигурация (`settings.py`)

| Параметр | Описание |
|---|---|
| `JPEG_QUALITY` | Качество JPEG (0–95) |
| `ROOT_FOLDER_NAME` | Название корневой папки для фото |
| `USE_DATE_SUBFOLDERS` | Создавать подпапки по датам |
| `FONT_SIZE` | Размер шрифта водяного знака |
| `THEME` | Цветовая схема (Classic iOS Dark) |

---

## 📋 Зависимости

Все библиотеки входят в **Pythonista 3** по умолчанию:
- `ui` — нативный UI для iOS
- `PIL` (Pillow) — обработка изображений
- `console` — системные диалоги iOS
- `photos` — доступ к камере и галерее

---

## ☕ Поддержать

[![Boosty](https://img.shields.io/badge/Boosty-%D0%BF%D0%BE%D0%B4%D0%B4%D0%B5%D1%80%D0%B6%D0%B0%D1%82%D1%8C-orange?style=for-the-badge)](https://boosty.to/kjznnetx/donate)
[![TON](https://img.shields.io/badge/TON-%D0%BE%D1%82%D0%BF%D1%80%D0%B0%D0%B2%D0%B8%D1%82%D1%8C-0098EA?style=for-the-badge&logo=telegram)](https://app.tonkeeper.com/transfer/UQCGEByMVxefI4hpLvoCOuvaS9EbDPC0d-wPzMCuBql9DFJW)

| Способ | Ссылка |
|---|---|
| 🚀 **Boosty** | [boosty.to/kjznnetx/donate](https://boosty.to/kjznnetx/donate) |
| 💎 **TON** | `UQCGEByMVxefI4hpLvoCOuvaS9EbDPC0d-wPzMCuBql9DFJW` |

---

## 📝 Лицензия

Частный проект. Все права защищены.
