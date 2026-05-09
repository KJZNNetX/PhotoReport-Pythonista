# data.py — Менеджер данных (JSON)
# Структура: {"Объект": ["Оборудование1", ...], "_settings": {...}}
import json
import os
import shutil
import console
from settings import CONFIG, DEFAULT_DATA, DEFAULT_RES_NAME, DEFAULT_RESOLUTIONS

class DataManager:
    """
    Менеджер данных для работы с объектами и настройками.
    Сохранение через временный файл (атомарное).
    При повреждении JSON — создаёт резервную копию.
    """

    def __init__(self):
        self.file_path = self._get_json_path()
        self.data = self._load_data()

    def _get_json_path(self):
        """Путь к файлу БД рядом со скриптом"""
        return os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            CONFIG["DATA_FILENAME"]
        )

    def _load_data(self):
        """Загрузка данных с защитой от повреждений"""
        if not os.path.exists(self.file_path):
            self._save_to_file(DEFAULT_DATA)
            return DEFAULT_DATA.copy()

        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                d = json.load(f)

            if not isinstance(d, dict):
                raise ValueError("Неверный формат: ожидается словарь")

            # Гарантируем наличие _settings
            if "_settings" not in d:
                d["_settings"] = {}
            if "current_res" not in d["_settings"]:
                d["_settings"]["current_res"] = DEFAULT_RES_NAME
            if "resolutions" not in d["_settings"]:
                d["_settings"]["resolutions"] = DEFAULT_RESOLUTIONS.copy()

            return d

        except json.JSONDecodeError as e:
            # Файл повреждён — сохраняем резервную копию
            backup = self.file_path + ".backup"
            try:
                shutil.copy2(self.file_path, backup)
                console.alert(
                    "Ошибка JSON",
                    f"Файл повреждён. Резервная копия:\n{backup}\n\n{e}",
                    "OK"
                )
            except Exception:
                console.alert("Ошибка JSON", str(e), "OK")
            return DEFAULT_DATA.copy()

        except Exception as e:
            console.alert("Ошибка чтения БД", str(e), "OK")
            return DEFAULT_DATA.copy()

    def _save_to_file(self, data):
        """Атомарное сохранение через временный файл"""
        temp_file = self.file_path + ".tmp"
        try:
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            if os.path.exists(self.file_path):
                os.replace(temp_file, self.file_path)
            else:
                os.rename(temp_file, self.file_path)
        except Exception as e:
            console.hud_alert(f"Ошибка сохранения: {e}", "error", 2)
            # Удаляем временный файл если остался
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            except Exception:
                pass

    # ──────────────────────────────────────────
    #  CRUD: ОБЪЕКТЫ
    # ──────────────────────────────────────────

    def get_all_objects(self):
        """Список всех объектов (без _settings)"""
        return sorted([k for k in self.data.keys() if not k.startswith('_')])

    def get_items(self, object_name):
        """Список оборудования для объекта"""
        return self.data.get(object_name, [])

    def add_object(self, name, items_list):
        """Добавить новый объект"""
        if not name or not name.strip():
            return False
        if name in self.data:
            console.hud_alert("Объект уже существует", "error")
            return False
        self.data[name] = items_list if isinstance(items_list, list) else []
        self._save_to_file(self.data)
        return True

    def update_object(self, old_name, new_name, new_items):
        """Обновить объект (имя и/или оборудование)"""
        if not new_name or not new_name.strip():
            return False
        if old_name != new_name and new_name in self.data:
            console.hud_alert("Имя уже занято", "error")
            return False
        if old_name != new_name and old_name in self.data:
            del self.data[old_name]
        self.data[new_name] = new_items if isinstance(new_items, list) else []
        self._save_to_file(self.data)
        return True

    def delete_object(self, name):
        """Удалить объект"""
        if name in self.data:
            del self.data[name]
            self._save_to_file(self.data)
            return True
        return False

    # ──────────────────────────────────────────
    #  НАСТРОЙКИ: РАЗРЕШЕНИЯ
    # ──────────────────────────────────────────

    def get_resolutions(self):
        return self.data["_settings"].get("resolutions", DEFAULT_RESOLUTIONS.copy())

    def get_current_resolution_name(self):
        return self.data["_settings"].get("current_res", DEFAULT_RES_NAME)

    def get_current_resolution_size(self):
        name = self.get_current_resolution_name()
        res_dict = self.get_resolutions()
        if name not in res_dict:
            if res_dict:
                name = list(res_dict.keys())[0]
                self.set_resolution(name)
            else:
                return (1024, 768)
        return tuple(res_dict[name])

    def set_resolution(self, res_name):
        if res_name not in self.get_resolutions():
            return False
        self.data["_settings"]["current_res"] = res_name
        self._save_to_file(self.data)
        return True

    def add_resolution(self, name, w, h):
        if not name or not name.strip():
            return False
        res_dict = self.get_resolutions()
        if name in res_dict:
            return False
        try:
            w, h = int(w), int(h)
        except (ValueError, TypeError):
            return False
        if w < 100 or h < 100 or w > 8192 or h > 8192:
            return False
        res_dict[name] = [w, h]
        self.data["_settings"]["resolutions"] = res_dict
        self._save_to_file(self.data)
        return True

    def delete_resolution(self, name):
        res_dict = self.get_resolutions()
        if name not in res_dict:
            return False
        if len(res_dict) <= 1:
            console.hud_alert("Нельзя удалить последнее", "error")
            return False
        del res_dict[name]
        self.data["_settings"]["resolutions"] = res_dict
        if self.get_current_resolution_name() == name:
            self.set_resolution(list(res_dict.keys())[0])
        else:
            self._save_to_file(self.data)
        return True

    # ──────────────────────────────────────────
    #  ОБЩИЕ НАСТРОЙКИ (ключ-значение) / GENERIC SETTINGS
    # ──────────────────────────────────────────

    def get_setting(self, key, default=None):
        """Get an arbitrary setting value from _settings."""
        return self.data["_settings"].get(key, default)

    def set_setting(self, key, value):
        """Save an arbitrary setting to _settings."""
        self.data["_settings"][key] = value
        self._save_to_file(self.data)


# Singleton instance
DB = DataManager()
