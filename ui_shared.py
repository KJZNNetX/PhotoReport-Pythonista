# ui_shared.py — Общие UI-компоненты для Pythonista 3
import ui
from settings import CONFIG
from data import DB


# ──────────────────────────────────────────────
#  УТИЛИТЫ
# ──────────────────────────────────────────────

def get_selected_row_index(sender):
    """Безопасное извлечение индекса строки (Pythonista quirk)"""
    try:
        sel = sender.selected_row
        if sel is None:
            return -1
        if isinstance(sel, tuple):
            return sel[1]
        return sel
    except Exception:
        return -1


def get_screen_width():
    """Ширина экрана (меньшая сторона)"""
    w, h = ui.get_screen_size()
    return min(w, h)


def pop_to_root(nav_view, levels=2):
    """Последовательно закрывает несколько экранов"""
    def do_pop(remaining):
        if remaining > 0:
            try:
                nav_view.pop_view()
                ui.delay(lambda: do_pop(remaining - 1), 0.3)
            except Exception:
                pass
    do_pop(levels)


# ──────────────────────────────────────────────
#  CARD FACTORY
# ──────────────────────────────────────────────

class CardFactory:
    @staticmethod
    def create(width=0, height=80):
        """Создаёт карточку с фоном и скруглением"""
        card = ui.View()
        card.background_color = CONFIG["THEME"]["card_bg"]
        card.corner_radius = CONFIG["THEME"]["corner_radius"]
        card.border_width = 0
        if width > 0:
            card.frame = (0, 0, width, height)
        return card


# ──────────────────────────────────────────────
#  НАВИГАЦИОННАЯ ПАНЕЛЬ
# ──────────────────────────────────────────────

def create_navbar(nav_view, view, title,
                  right_btn_img=None, right_btn_action=None,
                  right_btn_text=None,
                  right_btn2_img=None, right_btn2_action=None):
    """
    Универсальная навигационная панель.
    Главный экран — высокая шапка без кнопки «Назад».
    Подэкраны — компактная шапка с кнопкой «Назад».
    """
    sw = get_screen_width()
    is_main = (view.name == "Главная")

    NAV_H = CONFIG["UI"]["NAV_H_MAIN"] if is_main else CONFIG["UI"]["NAV_H_SUB"]
    SAFE_Y = CONFIG["UI"]["SAFE_AREA_TOP"]

    bar = ui.View(frame=(0, 0, view.width, NAV_H))
    bar.flex = 'W'
    bar.background_color = CONFIG["THEME"]["bg"]

    # Разделитель внизу навбара
    sep = ui.View(frame=(0, NAV_H - 1, view.width, 1))
    sep.background_color = CONFIG["THEME"]["separator"]
    sep.flex = 'W'
    bar.add_subview(sep)

    left_pad = 15
    right_pad = 15

    # Кнопка «Назад» (не для главного экрана)
    if nav_view and not is_main:
        btn_back = ui.Button(frame=(5, SAFE_Y, 70, 40))
        btn_back.image = ui.Image.named('iob:ios7_arrow_back_32')
        btn_back.tint_color = CONFIG["THEME"]["accent"]
        btn_back.action = lambda s: nav_view.pop_view()
        bar.add_subview(btn_back)
        left_pad = 60

    # Правая кнопка #2 (если есть)
    if right_btn2_action and right_btn2_img:
        btn2_x = view.width - 50
        btn2 = ui.Button(frame=(btn2_x, SAFE_Y, 40, 40))
        btn2.flex = 'L'
        btn2.tint_color = CONFIG["THEME"]["accent"]
        btn2.action = right_btn2_action
        btn2.image = ui.Image.named(right_btn2_img)
        bar.add_subview(btn2)
        right_pad = view.width - btn2_x + 10

    # Правая кнопка #1
    if right_btn_action:
        btn_w = 90
        btn_x = view.width - btn_w - (55 if right_btn2_action else 10)
        btn_right = ui.Button(frame=(btn_x, SAFE_Y, btn_w, 40))
        btn_right.flex = 'L'
        btn_right.tint_color = CONFIG["THEME"]["accent"]
        btn_right.action = right_btn_action

        if right_btn_img:
            btn_right.image = ui.Image.named(right_btn_img)
        elif right_btn_text:
            btn_right.title = right_btn_text
            btn_right.font = CONFIG["UI"]["FONT_NAV_TITLE"]

        bar.add_subview(btn_right)
        right_pad = view.width - btn_x + 10

    # Заголовок
    title_w = view.width - left_pad - right_pad
    lbl = ui.Label(frame=(left_pad, SAFE_Y, title_w, 40))
    lbl.text = title
    lbl.font = CONFIG["UI"]["FONT_NAV_TITLE"]
    lbl.text_color = 'white'
    lbl.alignment = ui.ALIGN_CENTER
    lbl.number_of_lines = 2
    lbl.flex = 'W'
    bar.add_subview(lbl)

    view.add_subview(bar)
    return NAV_H


# ──────────────────────────────────────────────
#  DATA SOURCE: Список объектов (главный экран)
# ──────────────────────────────────────────────

class ModernObjectDataSource(ui.ListDataSource):
    def __init__(self, items, select_callback=None, edit_callback=None, delete_callback=None):
        super().__init__(items)
        self.select_callback = select_callback
        self.edit_callback = edit_callback
        self.delete_callback = delete_callback

    def tableview_can_delete(self, tv, section, row):
        return True

    def tableview_delete(self, tv, section, row):
        if row < len(self.items) and self.delete_callback:
            self.delete_callback(self.items[row])

    def tableview_cell_for_row(self, tv, section, row):
        cell = ui.TableViewCell()
        cell.background_color = CONFIG["THEME"]["bg"]
        cell.selection_style = 'none'
        cell.selected_background_view = ui.View()

        try:
            item_name = self.items[row]
            item_list = DB.get_items(item_name)
            count = len(item_list) if item_list else 0
        except (IndexError, Exception):
            return cell

        sw = get_screen_width()
        mx = CONFIG["UI"]["SIDE_MARGIN"]
        my = CONFIG["UI"]["CARD_MARGIN_Y"]
        card_w = sw - mx * 2
        card_h = CONFIG["UI"]["CARD_HEIGHT"]

        # Карточка
        card = CardFactory.create(card_w, card_h)
        card.frame = (mx, my / 2, card_w, card_h)
        cell.content_view.add_subview(card)

        # Невидимая кнопка — тап по карточке
        btn_open = ui.Button(frame=(0, 0, card_w - 50, card_h))
        btn_open.action = lambda s, n=item_name: self.select_callback(n) if self.select_callback else None
        card.add_subview(btn_open)

        # Иконка
        icon = ui.ImageView(frame=(15, (card_h - 28) / 2, 28, 28))
        icon.image = ui.Image.named('iob:ios7_folder_outline_32')
        icon.tint_color = CONFIG["THEME"]["accent"]
        card.add_subview(icon)

        # Название
        lbl = ui.Label(frame=(55, 10, card_w - 120, 35))
        lbl.text = item_name
        lbl.font = CONFIG["UI"]["FONT_ITEM_TITLE"]
        lbl.text_color = CONFIG["THEME"]["text_primary"]
        lbl.number_of_lines = 2
        card.add_subview(lbl)

        # Подпись
        sub = ui.Label(frame=(55, 48, card_w - 120, 20))
        sub.text = f"{count} точек контроля"
        sub.font = CONFIG["UI"]["FONT_ITEM_SUB"]
        sub.text_color = CONFIG["THEME"]["text_secondary"]
        card.add_subview(sub)

        # Кнопка редактирования
        btn_edit = ui.Button(frame=(card_w - 50, 0, 50, card_h))
        btn_edit.image = ui.Image.named('iob:ios7_more_32')
        btn_edit.tint_color = CONFIG["THEME"]["text_secondary"]
        if self.edit_callback:
            btn_edit.action = lambda s, n=item_name: self.edit_callback(n)
        card.add_subview(btn_edit)

        # Вертикальный разделитель перед кнопкой
        vsep = ui.View(frame=(card_w - 51, 15, 1, card_h - 30))
        vsep.background_color = CONFIG["THEME"]["separator"]
        card.add_subview(vsep)

        return cell


# ──────────────────────────────────────────────
#  DATA SOURCE: Экран съёмки
# ──────────────────────────────────────────────

class ModernWorkDataSource(ui.ListDataSource):
    def tableview_can_delete(self, tv, section, row):
        return False

    def tableview_cell_for_row(self, tv, section, row):
        cell = ui.TableViewCell()
        cell.background_color = CONFIG["THEME"]["bg"]
        cell.selection_style = 'none'

        data = self.items[row]
        cnt_val = data['cnt']
        is_done = cnt_val > 0

        sw = get_screen_width()
        mx = CONFIG["UI"]["SIDE_MARGIN"]
        my = CONFIG["UI"]["CARD_MARGIN_Y"]
        card_w = sw - mx * 2
        card_h = CONFIG["UI"]["CARD_HEIGHT"]

        card = CardFactory.create(card_w, card_h)
        card.frame = (mx, my / 2, card_w, card_h)

        if is_done:
            card.border_width = 1
            card.border_color = CONFIG["THEME"]["success"]

        cell.content_view.add_subview(card)

        # Индикатор слева
        ind = ui.View(frame=(0, 0, 5, card_h))
        ind.background_color = CONFIG["THEME"]["success"] if is_done else CONFIG["THEME"]["separator"]
        ind.corner_radius = 2
        card.add_subview(ind)

        # Название
        lbl = ui.Label(frame=(18, 5, card_w - 70, card_h - 10))
        lbl.text = data['title']
        lbl.text_color = 'white' if is_done else CONFIG["THEME"]["text_secondary"]
        lbl.font = CONFIG["UI"]["FONT_ITEM_TITLE"]
        lbl.number_of_lines = 3
        card.add_subview(lbl)

        # Счётчик
        cnt_lbl = ui.Label(frame=(card_w - 50, 0, 45, card_h))
        cnt_lbl.text = str(cnt_val) if cnt_val > 0 else "—"
        cnt_lbl.font = CONFIG["UI"]["FONT_COUNT"]
        cnt_lbl.alignment = ui.ALIGN_CENTER
        cnt_lbl.text_color = CONFIG["THEME"]["success"] if is_done else CONFIG["THEME"]["separator"]
        card.add_subview(cnt_lbl)

        return cell


# ──────────────────────────────────────────────
#  DATA SOURCE: Настройки разрешений
# ──────────────────────────────────────────────

class SettingsDataSource(ui.ListDataSource):
    def __init__(self, items, resolutions, current_res, delete_handler):
        super().__init__(items)
        self.resolutions = resolutions
        self.current_res = current_res
        self.delete_handler = delete_handler

    def tableview_can_delete(self, tv, section, row):
        return True

    def tableview_delete(self, tv, section, row):
        if row < len(self.items) and self.delete_handler:
            self.delete_handler(self.items[row])

    def tableview_cell_for_row(self, tv, section, row):
        cell = ui.TableViewCell()
        cell.background_color = CONFIG["THEME"]["bg"]
        cell.selection_style = 'none'
        for sub in cell.content_view.subviews:
            sub.remove_from_superview()

        key = self.items[row]
        val = self.resolutions.get(key, [0, 0])
        is_current = (key == self.current_res)

        sw = get_screen_width()
        mx = CONFIG["UI"]["SIDE_MARGIN"]
        card_w = sw - mx * 2
        card_h = 75

        card = CardFactory.create(card_w, card_h)
        card.frame = (mx, 5, card_w, card_h)

        if is_current:
            card.border_width = 1
            card.border_color = CONFIG["THEME"]["success"]

        cell.content_view.add_subview(card)

        # Галочка для активного
        if is_current:
            check = ui.ImageView(frame=(card_w - 40, (card_h - 28) / 2, 28, 28))
            check.image = ui.Image.named('iob:checkmark_32')
            check.tint_color = CONFIG["THEME"]["success"]
            card.add_subview(check)

        # Название
        lbl = ui.Label(frame=(20, 12, card_w - 70, 25))
        lbl.text = key
        lbl.text_color = 'white' if is_current else CONFIG["THEME"]["text_secondary"]
        lbl.font = ('<system-bold>', 16)
        card.add_subview(lbl)

        # Размеры
        sub = ui.Label(frame=(20, 40, card_w - 70, 20))
        sub.text = f"{val[0]} × {val[1]} px"
        sub.text_color = CONFIG["THEME"]["text_secondary"]
        sub.font = CONFIG["UI"]["FONT_ITEM_SUB"]
        card.add_subview(sub)

        return cell
