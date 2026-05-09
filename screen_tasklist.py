# screen_tasklist.py — Equipment / task selection screen
import ui
import console
from settings import CONFIG
from data import DB
from i18n import T
from ui_shared import create_navbar, CardFactory, get_screen_width, get_selected_row_index
from screen_work import show_work_screen


def show_task_list(nav_view, object_name):
    """Shows equipment list with checkboxes + Select All button."""
    items = DB.get_items(object_name)
    sw = get_screen_width()
    _, sh = ui.get_screen_size()

    view = ui.View(frame=(0, 0, sw, sh))
    view.name = object_name
    view.background_color = CONFIG["THEME"]["bg"]
    view.flex = 'WH'

    # ── CHECKBOX DATA SOURCE ──
    class CheckSource(ui.ListDataSource):
        def __init__(self, items):
            super().__init__(items)
            self.checked = set()

        def tableview_can_delete(self, tv, section, row):
            return False

        def tableview_cell_for_row(self, tv, section, row):
            cell = ui.TableViewCell()
            cell.background_color = CONFIG["THEME"]["bg"]
            cell.selection_style = 'none'
            cell.selected_background_view = ui.View()

            mx = CONFIG["UI"]["SIDE_MARGIN"]
            my = CONFIG["UI"]["CARD_MARGIN_Y"]
            card_w = sw - mx * 2
            card_h = CONFIG["UI"]["CARD_HEIGHT"]

            card = CardFactory.create(card_w, card_h)
            card.frame = (mx, my / 2, card_w, card_h)

            is_checked = row in self.checked

            if is_checked:
                card.border_width = 1.5
                card.border_color = CONFIG["THEME"]["accent"]

            cell.content_view.add_subview(card)

            # Checkbox icon
            check_size = 28
            check_x = card_w - 45
            check = ui.ImageView(frame=(
                check_x, (card_h - check_size) / 2,
                check_size, check_size
            ))
            if is_checked:
                check.image = ui.Image.named('iob:checkmark_circled_32')
                check.tint_color = CONFIG["THEME"]["accent"]
            else:
                check.image = ui.Image.named('iob:ios7_circle_outline_32')
                check.tint_color = CONFIG["THEME"]["separator"]
            card.add_subview(check)

            # Label
            lbl = ui.Label(frame=(15, 5, check_x - 20, card_h - 10))
            lbl.text = self.items[row]
            lbl.text_color = 'white'
            lbl.font = CONFIG["UI"]["FONT_ITEM_TITLE"]
            lbl.number_of_lines = 3
            card.add_subview(lbl)

            return cell

    ds = CheckSource(items)

    # ── BUTTONS ──
    def start_action(s):
        selected = [ds.items[i] for i in sorted(ds.checked)]
        if selected:
            show_work_screen(nav_view, object_name, selected)
        else:
            console.hud_alert(T['select_type'], "error")

    def toggle_all(s):
        if len(ds.checked) == len(items):
            ds.checked.clear()
        else:
            ds.checked = set(range(len(items)))
        tv.reload_data()

    # Use a language-aware label for "Select All"
    _SELECT_ALL = {'ru': '☑ Выбрать всё', 'en': '☑ Select All'}
    _lang = DB.get_setting('language', 'ru')
    _select_all_lbl = _SELECT_ALL.get(_lang, _SELECT_ALL['ru'])

    nav_h = create_navbar(
        nav_view, view, object_name,
        right_btn_text=T['finish'],
        right_btn_action=start_action
    )

    btn_all = ui.Button(frame=(15, nav_h + 5, sw - 30, 36))
    btn_all.title = _select_all_lbl
    btn_all.font = ('<system>', 14)
    btn_all.tint_color = CONFIG["THEME"]["accent"]
    btn_all.background_color = CONFIG["THEME"]["card_bg"]
    btn_all.corner_radius = 8
    btn_all.action = toggle_all
    view.add_subview(btn_all)

    # Table
    table_top = nav_h + 48
    tv = ui.TableView(frame=(0, table_top, sw, view.height - table_top))
    tv.flex = 'WH'
    tv.data_source = ds
    tv.delegate = ds
    tv.background_color = CONFIG["THEME"]["bg"]
    tv.separator_style = 'none'
    tv.row_height = CONFIG["UI"]["ROW_HEIGHT"]

    def on_tap(sender):
        row = get_selected_row_index(sender)
        if row < 0:
            return
        if row in ds.checked:
            ds.checked.remove(row)
        else:
            ds.checked.add(row)
        tv.reload_data()

    ds.action = on_tap

    view.add_subview(tv)
    nav_view.push_view(view)
