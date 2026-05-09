# screen_editor.py — Редактор объекта (создание / редактирование)
import ui
import console
from settings import CONFIG
from data import DB
from ui_shared import create_navbar, get_screen_width


def show_editor(nav_view, object_name=None, update_callback=None):
    """
    Экран создания/редактирования объекта.
    Если object_name=None — создание нового (с выбором шаблона).
    Иначе — редактирование существующего.
    """
    is_new = (object_name is None)

    # Для нового объекта — предлагаем шаблон
    if is_new:
        _show_template_then_editor(nav_view, update_callback)
    else:
        _show_editor_view(nav_view, object_name, update_callback, is_new=False)


def _show_template_then_editor(nav_view, update_callback):
    """Показывает выбор шаблона, затем открывает редактор"""
    templates = CONFIG["TEMPLATES"]
    template_names = list(templates.keys())

    try:
        import dialogs
        choice = dialogs.list_dialog("Шаблон", template_names)
        if choice is None:
            return  # Отменили выбор
        prefill_items = templates.get(choice, [])
    except ImportError:
        # Если dialogs недоступен — открываем пустой редактор
        prefill_items = []

    _show_editor_view(nav_view, None, update_callback, is_new=True, prefill_items=prefill_items)


def _show_editor_view(nav_view, object_name, update_callback, is_new=True, prefill_items=None):
    """Основной экран редактора"""
    title = "Новый объект" if is_new else "Редактирование"
    current_name = "" if is_new else object_name
    sw = get_screen_width()
    _, sh = ui.get_screen_size()

    if is_new:
        curr_items = prefill_items if prefill_items else []
    else:
        curr_items = DB.get_items(current_name)

    items_text = "\n".join(curr_items)

    view = ui.View(frame=(0, 0, sw, sh))
    view.name = title
    view.background_color = CONFIG["THEME"]["bg"]
    view.flex = 'WH'

    # ── СОХРАНЕНИЕ ──
    def save(s):
        name = tf.text.strip()
        if not name:
            console.hud_alert("Введите название!", "error")
            return

        raw = text_view.text.replace(',', '\n')
        item_list = [x.strip() for x in raw.split('\n') if x.strip()]

        if is_new:
            ok = DB.add_object(name, item_list)
        else:
            ok = DB.update_object(current_name, name, item_list)

        if ok:
            if update_callback:
                update_callback()
            nav_view.pop_view()
        # Если не ok — DB уже показал ошибку через hud_alert

    # ── УДАЛЕНИЕ ──
    def delete(s):
        try:
            ans = console.alert(
                "Удаление",
                f"Удалить «{current_name}»?",
                "Удалить", "Отмена",
                hide_cancel_button=True
            )
            if ans == 1:
                DB.delete_object(current_name)
                if update_callback:
                    update_callback()
                nav_view.pop_view()
        except KeyboardInterrupt:
            pass

    # Навбар
    if is_new:
        nav_h = create_navbar(nav_view, view, title,
                              right_btn_text="Готово",
                              right_btn_action=save)
    else:
        nav_h = create_navbar(nav_view, view, title,
                              right_btn_text="Готово",
                              right_btn_action=save,
                              right_btn2_img='iob:trash_b_32',
                              right_btn2_action=delete)

    # ── ПОЛЕ НАЗВАНИЯ ──
    lbl_name = ui.Label(frame=(20, nav_h + 15, sw - 40, 18))
    lbl_name.text = "НАЗВАНИЕ ОБЪЕКТА"
    lbl_name.font = CONFIG["UI"]["FONT_SECTION"]
    lbl_name.text_color = CONFIG["THEME"]["text_secondary"]
    view.add_subview(lbl_name)

    tf = ui.TextField(frame=(15, nav_h + 38, sw - 30, 46))
    tf.text = current_name
    tf.placeholder = "Например: ПС 500 кВ..."
    tf.background_color = CONFIG["THEME"]["card_bg"]
    tf.text_color = 'white'
    tf.corner_radius = 10
    tf.font = ('<system-bold>', 17)
    tf.bordered = False
    tf.clear_button_mode = 'always'
    tf.keyboard_appearance = 'dark'
    # Внутренний отступ слева
    tf.left_view = ui.View(frame=(0, 0, 12, 46))
    view.add_subview(tf)

    # ── ПОЛЕ ОБОРУДОВАНИЯ ──
    lbl_items = ui.Label(frame=(20, nav_h + 95, sw - 40, 18))
    lbl_items.text = "ОБОРУДОВАНИЕ (каждое с новой строки)"
    lbl_items.font = CONFIG["UI"]["FONT_SECTION"]
    lbl_items.text_color = CONFIG["THEME"]["text_secondary"]
    view.add_subview(lbl_items)

    tv_top = nav_h + 118
    text_view = ui.TextView(frame=(15, tv_top, sw - 30, sh - tv_top - 20))
    text_view.text = items_text
    text_view.background_color = CONFIG["THEME"]["card_bg"]
    text_view.text_color = '#DDD'
    text_view.corner_radius = 10
    text_view.font = CONFIG["UI"]["FONT_BODY"]
    text_view.keyboard_appearance = 'dark'
    text_view.flex = 'WH'
    view.add_subview(text_view)

    nav_view.push_view(view)
