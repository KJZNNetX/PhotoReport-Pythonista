# logic.py — Обработка фото, ZIP-экспорт, статистика
import os
import re
import zipfile
import console
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
from settings import CONFIG
from data import DB

# Совместимость с разными версиями Pillow
RESAMPLE = getattr(Image, 'LANCZOS', getattr(Image, 'ANTIALIAS', Image.BICUBIC))


# ──────────────────────────────────────────────
#  ПУТИ
# ──────────────────────────────────────────────

def get_storage_path():
    """Путь к корню Documents (на уровень выше папки приложения)"""
    app_folder = os.path.dirname(os.path.abspath(__file__))
    return os.path.dirname(app_folder)


def sanitize_filename(name):
    """Убирает недопустимые символы из имени файла"""
    return re.sub(r'[\\/*?:"<>|]', "", name).strip()


def get_object_root_folder(object_name):
    """Корневая папка объекта (без даты)"""
    root = os.path.join(get_storage_path(), CONFIG["ROOT_FOLDER_NAME"])
    return os.path.join(root, sanitize_filename(object_name))


def get_target_folder(object_name):
    """
    Папка для сохранения фото.
    Если USE_DATE_SUBFOLDERS — создаёт подпапку с датой.
    """
    obj_folder = get_object_root_folder(object_name)
    if CONFIG["USE_DATE_SUBFOLDERS"]:
        date_str = datetime.now().strftime("%Y-%m-%d")
        final_folder = os.path.join(obj_folder, date_str)
    else:
        final_folder = obj_folder
    os.makedirs(final_folder, exist_ok=True)
    return final_folder


def get_unique_filepath(folder, prefix, name):
    """Уникальное имя файла: 1. Название.jpg, 1.1 Название.jpg, ..."""
    clean = sanitize_filename(name)
    base = f"{prefix}. {clean}.jpg"
    full_path = os.path.join(folder, base)
    if not os.path.exists(full_path):
        return full_path
    counter = 1
    while True:
        new_path = os.path.join(folder, f"{prefix}.{counter} {clean}.jpg")
        if not os.path.exists(new_path):
            return new_path
        counter += 1


# ──────────────────────────────────────────────
#  ОБРАБОТКА И СОХРАНЕНИЕ ФОТО
# ──────────────────────────────────────────────

def process_and_save(img, object_name, type_name, number):
    """
    Сжимает фото, наносит водяной знак с датой,
    сохраняет .orig (без даты) и .jpg (с датой), перенося EXIF.
    """
    try:
        # ФИКС 1: Выправляем ориентацию (на iOS вертикальные фото хранятся боком с флагом EXIF)
        try:
            from PIL import ImageOps
            img = ImageOps.exif_transpose(img)
        except Exception:
            pass

        # ФИКС 2: Изымаем EXIF (в т.ч. GPS-координаты), иначе Pillow их сотрёт
        exif_obj = img.getexif()
        if exif_obj is not None and 0x0112 in exif_obj:
            del exif_obj[0x0112]
        
        try:
            exif_dict = exif_obj.tobytes()
        except Exception:
            exif_dict = img.info.get('exif')

        target_size = DB.get_current_resolution_size()
        img.thumbnail(target_size, RESAMPLE)

        folder = get_target_folder(object_name)
        final_path = get_unique_filepath(folder, number, type_name)

        # Сохраняем чистый оригинал (переносим EXIF, если он есть)
        clean_path = final_path + ".orig"
        if exif_dict:
            img.save(clean_path, "JPEG", quality=CONFIG["JPEG_QUALITY"], exif=exif_dict)
        else:
            img.save(clean_path, "JPEG", quality=CONFIG["JPEG_QUALITY"])

        # Наносим водяной знак с датой
        real_w, real_h = img.size
        draw = ImageDraw.Draw(img)
        
        # ФИКС 3: Продвинутый graceful fallback для шрифтов Pythonista
        font = None
        for font_name in ["Arial-BoldMT", "Arial", "Helvetica-Bold", "Helvetica"]:
            try:
                font = ImageFont.truetype(font_name, CONFIG["FONT_SIZE"])
                break
            except IOError:
                pass
        if font is None:
            font = ImageFont.load_default()

        timestamp = datetime.now().strftime("%d.%m.%Y %H:%M")

        # Вычисляем размер текста
        if hasattr(draw, 'textbbox'):
            bbox = draw.textbbox((0, 0), timestamp, font=font)
            text_w = bbox[2] - bbox[0]
            text_h = bbox[3] - bbox[1]
        else:
            text_w, text_h = draw.textsize(timestamp, font=font)

        x = real_w - text_w - 20
        y = real_h - text_h - 20

        # Тень текста
        for dx, dy in [(-1, -1), (-1, 1), (1, -1), (1, 1), (0, 2)]:
            draw.text((x + dx, y + dy), timestamp, font=font, fill="black")
        # Основной текст
        draw.text((x, y), timestamp, font=font, fill="yellow")

        if exif_dict:
            img.save(final_path, "JPEG", quality=CONFIG["JPEG_QUALITY"], exif=exif_dict)
        else:
            img.save(final_path, "JPEG", quality=CONFIG["JPEG_QUALITY"])

        del img
        console.hud_alert("✅ Сохранено", "success", 0.5)
        return True

    except Exception as e:
        console.alert("Ошибка сохранения", str(e), "OK")
        return False


# ──────────────────────────────────────────────
#  ЭКСПОРТ В ZIP
# ──────────────────────────────────────────────

def export_to_zip(object_name):
    """
    Архивирует ВСЕ фото объекта (рекурсивно).
    Пропускает .orig файлы.
    Открывает диалог «Поделиться» после создания.
    """
    try:
        obj_folder = get_object_root_folder(object_name)

        if not os.path.exists(obj_folder):
            console.hud_alert("Папка не найдена", "error")
            return False

        # Считаем файлы
        photo_files = []
        for root, _, files in os.walk(obj_folder):
            for f in files:
                if f.lower().endswith(('.jpg', '.jpeg', '.png')) and not f.endswith('.orig'):
                    photo_files.append(os.path.join(root, f))

        if not photo_files:
            console.hud_alert("Нет фото для экспорта", "error")
            return False

        archive_name = f"{sanitize_filename(object_name)}_{datetime.now().strftime('%Y-%m-%d')}"
        output_zip = os.path.join(get_storage_path(), archive_name + ".zip")

        console.show_activity("Архивация...")

        with zipfile.ZipFile(output_zip, 'w', zipfile.ZIP_DEFLATED) as zf:
            for fpath in photo_files:
                rel_path = os.path.relpath(fpath, obj_folder)
                zf.write(fpath, rel_path)

        console.hide_activity()

        if os.path.exists(output_zip):
            console.open_in(output_zip)
            return True

    except Exception as e:
        try:
            console.hide_activity()
        except Exception:
            pass
        console.alert("Ошибка ZIP", str(e), "OK")
        return False


# ──────────────────────────────────────────────
#  СТАТИСТИКА
# ──────────────────────────────────────────────

def get_statistics():
    """
    Сканирует папку с фотоотчётами и возвращает статистику:
    {
        "total_photos": int,
        "total_size_mb": float,
        "objects": [
            {"name": str, "count": int, "size_mb": float, "last_date": str},
            ...
        ]
    }
    """
    root = os.path.join(get_storage_path(), CONFIG["ROOT_FOLDER_NAME"])
    stats = {"total_photos": 0, "total_size_mb": 0.0, "objects": []}

    if not os.path.exists(root):
        return stats

    for obj_name in sorted(os.listdir(root)):
        obj_path = os.path.join(root, obj_name)
        if not os.path.isdir(obj_path):
            continue

        count = 0
        total_size = 0
        last_mtime = 0

        for dirpath, _, filenames in os.walk(obj_path):
            for f in filenames:
                if f.lower().endswith(('.jpg', '.jpeg', '.png')) and not f.endswith('.orig'):
                    fpath = os.path.join(dirpath, f)
                    try:
                        fsize = os.path.getsize(fpath)
                        mtime = os.path.getmtime(fpath)
                        count += 1
                        total_size += fsize
                        if mtime > last_mtime:
                            last_mtime = mtime
                    except OSError:
                        pass

        if count > 0:
            size_mb = round(total_size / (1024 * 1024), 1)
            last_date = datetime.fromtimestamp(last_mtime).strftime("%d.%m.%Y") if last_mtime else "—"
            stats["objects"].append({
                "name": obj_name,
                "count": count,
                "size_mb": size_mb,
                "last_date": last_date,
            })
            stats["total_photos"] += count
            stats["total_size_mb"] += size_mb

    stats["total_size_mb"] = round(stats["total_size_mb"], 1)
    return stats


def get_photos_for_object(object_name):
    """Возвращает список путей к фото объекта (без .orig), отсортированных по времени"""
    obj_folder = get_object_root_folder(object_name)
    files = []
    if not os.path.exists(obj_folder):
        return files

    for root, _, filenames in os.walk(obj_folder):
        for f in filenames:
            if f.lower().endswith(('.jpg', '.jpeg', '.png')) and not f.endswith('.orig'):
                files.append(os.path.join(root, f))

    try:
        files.sort(key=lambda x: os.path.getmtime(x))
    except Exception:
        pass
    return files


# ──────────────────────────────────────────────
#  РЕДАКТИРОВАНИЕ ДАТЫ НА ФОТО
# ──────────────────────────────────────────────

def update_photo_date(fpath, new_date_str):
    """
    Перерисовывает дату на фото.
    Если есть .orig — берёт чистый оригинал.
    Меняет mtime файла на новую дату.
    """
    try:
        clean_path = fpath + ".orig"

        if os.path.exists(clean_path):
            img = Image.open(clean_path).copy()
        else:
            console.hud_alert("Нет оригинала — дата будет перекрыта", "error", 1)
            img = Image.open(fpath)

        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("Helvetica-Bold", CONFIG["FONT_SIZE"])
        except IOError:
            font = ImageFont.load_default()

        if hasattr(draw, 'textbbox'):
            bbox = draw.textbbox((0, 0), new_date_str, font=font)
            text_w = bbox[2] - bbox[0]
            text_h = bbox[3] - bbox[1]
        else:
            text_w, text_h = draw.textsize(new_date_str, font=font)

        real_w, real_h = img.size
        x = real_w - text_w - 20
        y = real_h - text_h - 20

        # Тень + текст
        for dx, dy in [(-1, -1), (-1, 1), (1, -1), (1, 1), (0, 2)]:
            draw.text((x + dx, y + dy), new_date_str, font=font, fill="black")
        draw.text((x, y), new_date_str, font=font, fill="yellow")

        img.save(fpath, "JPEG", quality=CONFIG["JPEG_QUALITY"])

        # Обновляем системное время файла
        try:
            dt_obj = datetime.strptime(new_date_str, "%d.%m.%Y %H:%M")
            ts = dt_obj.timestamp()
            os.utime(fpath, (ts, ts))
            if os.path.exists(clean_path):
                os.utime(clean_path, (ts, ts))
        except ValueError:
            pass  # Если формат даты не совпал — просто не меняем mtime

        return True

    except Exception as e:
        console.alert("Ошибка", str(e), "OK")
        return False


# ╔════════════════════════════════════════════════════════╗
# ║  ПАРСИНГ WORD (.docx) — ЗАКОММЕНТИРОВАН               ║
# ║  Раскомментируйте, если нужно импортировать            ║
# ║  оборудование из протоколов ПС                         ║
# ╚════════════════════════════════════════════════════════╝

# import xml.etree.ElementTree as ET
#
# def extract_text_from_docx(file_path):
#     """Извлекает текст из .docx файла"""
#     try:
#         with zipfile.ZipFile(file_path) as z:
#             xml_content = z.read('word/document.xml')
#         tree = ET.fromstring(xml_content)
#         ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
#         lines = []
#         for p in tree.findall('.//w:p', ns):
#             p_text = ""
#             for child in p.iter():
#                 if child.tag == f"{{{ns['w']}}}t" and child.text:
#                     p_text += child.text
#                 elif child.tag == f"{{{ns['w']}}}br":
#                     p_text += "\n"
#             for subline in p_text.split('\n'):
#                 if subline.strip():
#                     lines.append(subline.strip())
#         return lines
#     except Exception as e:
#         console.alert("Ошибка чтения Word", str(e), "OK")
#         return []
#
#
# def parse_protocol_lines(lines):
#     """Парсит строки протокола ПС и извлекает объект + оборудование"""
#     obj_name = ""
#     equipments = []
#     for i, line in enumerate(lines):
#         text = line.strip()
#         text_lower = text.lower()
#         if not obj_name and ("пс " in text_lower or "подстанци" in text_lower):
#             m = re.search(
#                 r'((?:ПС|подстанци.)\s+.*?)(?:\s+в\s+объем|\s+ТО|:|$)',
#                 text, re.IGNORECASE
#             )
#             if m:
#                 obj_name = m.group(1).strip()
#         if "инвентарн" in text_lower and "номер" in text_lower:
#             if i > 0:
#                 eq_name = lines[i - 1].strip()
#                 if "наименование" in eq_name.lower() or "п/п" in eq_name.lower():
#                     continue
#                 if len(eq_name) < 20 and i > 1:
#                     prev = lines[i - 2].strip()
#                     if not prev.isdigit() and "наименование" not in prev.lower():
#                         eq_name = prev + " " + eq_name
#                 eq_name = re.sub(r'^\d+[\.)]?\s*', '', eq_name).strip()
#                 if eq_name and eq_name not in equipments:
#                     equipments.append(eq_name)
#     # Стандартные точки
#     constants = [
#         "Наименование объекта", "Наименование помещения",
#         "Общий вид УС", "Журнал записи работ"
#     ]
#     final = constants + equipments
#     # Проверка АКБ
#     has_akb = any("акб" in eq.lower() or "аккумулятор" in eq.lower() for eq in equipments)
#     if has_akb:
#         final += ["Измерение емкости", "Измерение температуры", "Журнал записи АКБ"]
#     return obj_name, final
