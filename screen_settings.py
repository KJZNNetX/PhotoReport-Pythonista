# screen_settings.py — Настройки (управление разрешениями)
import ui
import console
from settings import CONFIG
from data import DB
from ui_shared import (
    create_navbar, SettingsDataSource,
    get_screen_width, get_selected_row_index
)


def show_settings(nav_view):
    """Экран настроек разрешения фото"""
    resolutions = DB.get_resolutions()
    res_keys = sorted(list(resolutions.keys()))
    current_res = DB.get_current_resolution_name()

    sw = get_screen_width()
    _, sh = ui.get_screen_size()

    view = ui.View(frame=(0, 0, sw, sh))
    view.name = "Настройки"
    view.background_color = CONFIG["THEME"]["bg"]
    view.flex = 'WH'

    # ── УДАЛЕНИЕ РАЗРЕШЕНИЯ ──
    def delete_handler(key):
        if key == current_res:
            console.hud_alert("Нельзя удалить активное", "error")
            ui.delay(lambda: tv.reload_data(), 0.1)
            return
        if DB.delete_resolution(key):
            if key in resolutions:
                del resolutions[key]
            ds.items = sorted(list(resolutions.keys()))
            ui.delay(lambda: tv.reload_data(), 0.1)

    ds = SettingsDataSource(res_keys, resolutions, current_res, delete_handler)

    # ── ДОБАВЛЕНИЕ РАЗРЕШЕНИЯ ──
    def add_resolution(s):
        try:
            import dialogs
            form = [
                {'type': 'text', 'title': 'Название', 'key': 'name', 'value': ''},
                {'type': 'number', 'title': 'Ширина (px)', 'key': 'w', 'value': '1920'},
                {'type': 'number', 'title': 'Высота (px)', 'key': 'h', 'value': '1080'},
            ]
            result = dialogs.form_dialog(title="Новое разрешение", fields=form)
            if result and result.get('name'):
                name = result['name']
                w = result.get('w', '1920')
                h = result.get('h', '1080')
                if DB.add_resolution(name, w, h):
                    resolutions[name] = [int(w), int(h)]
                    ds.items = sorted(list(resolutions.keys()))
                    tv.reload_data()
                    console.hud_alert("Добавлено", "success", 0.5)
        except ImportError:
            console.hud_alert("Модуль dialogs недоступен", "error")

    nav_h = create_navbar(
        nav_view, view, "Настройки",
        right_btn_img='iob:plus_32',
        right_btn_action=add_resolution
    )

    # ── ИНФОРМАЦИЯ ──
    info = ui.Label(frame=(20, nav_h + 5, sw - 40, 20))
    info.text = "Нажмите для выбора · Свайп для удаления"
    info.font = ('<system>', 11)
    info.text_color = CONFIG["THEME"]["text_secondary"]
    info.alignment = ui.ALIGN_CENTER
    view.add_subview(info)

    # ── ТАБЛИЦА ──
    table_top = nav_h + 30
    tv = ui.TableView(frame=(0, table_top, sw, view.height - table_top))
    tv.flex = 'WH'
    tv.data_source = ds
    tv.delegate = ds
    tv.background_color = CONFIG["THEME"]["bg"]
    tv.separator_style = 'none'
    tv.row_height = 88

    def on_select(sender):
        row = get_selected_row_index(sender)
        if row < 0:
            return
        key = ds.items[row]
        DB.set_resolution(key)
        ds.current_res = key
        tv.reload_data()
        console.hud_alert(f"Выбрано: {key}", "success", 0.5)

    ds.action = on_select

    view.add_subview(tv)
    nav_view.push_view(view)
