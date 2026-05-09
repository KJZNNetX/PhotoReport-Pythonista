# screen_settings.py — Settings (photo resolution + language switcher)
import ui
import console
from settings import CONFIG
from data import DB
from i18n import T
from ui_shared import (
    create_navbar, SettingsDataSource,
    get_screen_width, get_selected_row_index
)


def show_settings(nav_view):
    """Settings screen: language switcher + photo resolution."""
    resolutions = DB.get_resolutions()
    res_keys = sorted(list(resolutions.keys()))
    current_res = DB.get_current_resolution_name()

    sw = get_screen_width()
    _, sh = ui.get_screen_size()

    view = ui.View(frame=(0, 0, sw, sh))
    view.name = T['settings']
    view.background_color = CONFIG["THEME"]["bg"]
    view.flex = 'WH'

    nav_h = create_navbar(
        nav_view, view, T['settings'],
        right_btn_img='iob:plus_32',
        right_btn_action=lambda s: add_resolution(s)
    )

    # ── LANGUAGE SECTION ──
    lang_section_y = nav_h + 12
    lbl_lang_section = ui.Label(frame=(20, lang_section_y, sw - 40, 18))
    lbl_lang_section.text = T['language_section']
    lbl_lang_section.font = CONFIG["UI"]["FONT_SECTION"]
    lbl_lang_section.text_color = CONFIG["THEME"]["text_secondary"]
    view.add_subview(lbl_lang_section)

    lang_card_y = lang_section_y + 22
    lang_card_h = 56
    mx = CONFIG["UI"]["SIDE_MARGIN"]
    card_w = sw - mx * 2

    # Language card background
    lang_card = ui.View(frame=(mx, lang_card_y, card_w, lang_card_h))
    lang_card.background_color = CONFIG["THEME"]["card_bg"]
    lang_card.corner_radius = CONFIG["THEME"]["corner_radius"]
    view.add_subview(lang_card)

    current_lang = DB.get_setting('language', 'ru')

    # 🇷🇺 button
    btn_ru = ui.Button(frame=(0, 0, card_w // 2, lang_card_h))
    btn_ru.title = '🇷🇺  Русский'
    btn_ru.font = ('<system-bold>', 15) if current_lang == 'ru' else ('<system>', 15)
    btn_ru.tint_color = CONFIG["THEME"]["accent"] if current_lang == 'ru' else CONFIG["THEME"]["text_secondary"]
    btn_ru.corner_radius = CONFIG["THEME"]["corner_radius"]
    if current_lang == 'ru':
        btn_ru.background_color = '#1A3A5C'
    lang_card.add_subview(btn_ru)

    # Divider
    div = ui.View(frame=(card_w // 2, 10, 1, lang_card_h - 20))
    div.background_color = CONFIG["THEME"]["separator"]
    lang_card.add_subview(div)

    # 🇬🇧 button
    btn_en = ui.Button(frame=(card_w // 2, 0, card_w // 2, lang_card_h))
    btn_en.title = '🇬🇧  English'
    btn_en.font = ('<system-bold>', 15) if current_lang == 'en' else ('<system>', 15)
    btn_en.tint_color = CONFIG["THEME"]["accent"] if current_lang == 'en' else CONFIG["THEME"]["text_secondary"]
    btn_en.corner_radius = CONFIG["THEME"]["corner_radius"]
    if current_lang == 'en':
        btn_en.background_color = '#1A3A5C'
    lang_card.add_subview(btn_en)

    def switch_lang(new_lang):
        DB.set_setting('language', new_lang)
        # Reload screen to reflect new language
        nav_view.pop_view()
        ui.delay(lambda: show_settings(nav_view), 0.25)

    btn_ru.action = lambda s: switch_lang('ru')
    btn_en.action = lambda s: switch_lang('en')

    # ── RESOLUTION SECTION ──
    res_section_y = lang_card_y + lang_card_h + 18
    lbl_res_section = ui.Label(frame=(20, res_section_y, sw - 40, 18))
    lbl_res_section.text = T['resolution_section']
    lbl_res_section.font = CONFIG["UI"]["FONT_SECTION"]
    lbl_res_section.text_color = CONFIG["THEME"]["text_secondary"]
    view.add_subview(lbl_res_section)

    # ── RESOLUTION DELETE ──
    def delete_handler(key):
        if key == current_res:
            console.hud_alert(T['cannot_delete_active'], "error")
            ui.delay(lambda: tv.reload_data(), 0.1)
            return
        if DB.delete_resolution(key):
            if key in resolutions:
                del resolutions[key]
            ds.items = sorted(list(resolutions.keys()))
            ui.delay(lambda: tv.reload_data(), 0.1)

    ds = SettingsDataSource(res_keys, resolutions, current_res, delete_handler)

    # ── RESOLUTION ADD ──
    def add_resolution(s):
        try:
            import dialogs
            form = [
                {'type': 'text',   'title': T['res_name'],   'key': 'name', 'value': ''},
                {'type': 'number', 'title': T['res_width'],  'key': 'w',    'value': '1920'},
                {'type': 'number', 'title': T['res_height'], 'key': 'h',    'value': '1080'},
            ]
            result = dialogs.form_dialog(title=T['new_resolution'], fields=form)
            if result and result.get('name'):
                name = result['name']
                w = result.get('w', '1920')
                h = result.get('h', '1080')
                if DB.add_resolution(name, w, h):
                    resolutions[name] = [int(w), int(h)]
                    ds.items = sorted(list(resolutions.keys()))
                    tv.reload_data()
                    console.hud_alert(T['added'], "success", 0.5)
        except ImportError:
            console.hud_alert(T['dialogs_unavail'], "error")

    # Hint label
    info = ui.Label(frame=(20, res_section_y + 22, sw - 40, 20))
    info.text = T['tap_select_swipe']
    info.font = ('<system>', 11)
    info.text_color = CONFIG["THEME"]["text_secondary"]
    info.alignment = ui.ALIGN_CENTER
    view.add_subview(info)

    # ── RESOLUTION TABLE ──
    table_top = res_section_y + 46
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
        console.hud_alert(T['selected'].format(key), "success", 0.5)

    ds.action = on_select

    view.add_subview(tv)
    nav_view.push_view(view)
