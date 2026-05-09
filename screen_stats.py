# screen_stats.py — Экран статистики
import ui
from settings import CONFIG
from logic import get_statistics
from ui_shared import create_navbar, CardFactory, get_screen_width


def show_stats(nav_view):
    """
    Экран статистики:
    - Общее кол-во фото
    - Объём на диске
    - Кол-во объектов с фото
    - По каждому объекту: фото, размер, последняя дата
    """
    sw = get_screen_width()
    _, sh = ui.get_screen_size()

    stats = get_statistics()

    view = ui.View(frame=(0, 0, sw, sh))
    view.name = "Статистика"
    view.background_color = CONFIG["THEME"]["bg"]
    view.flex = 'WH'

    nav_h = create_navbar(nav_view, view, "Статистика")

    # ── СВОДНАЯ КАРТОЧКА ──
    mx = CONFIG["UI"]["SIDE_MARGIN"]
    card_w = sw - mx * 2
    summary_h = 90

    summary_card = CardFactory.create(card_w, summary_h)
    summary_card.frame = (mx, nav_h + 10, card_w, summary_h)
    view.add_subview(summary_card)

    # Три метрики в ряд
    col_w = card_w // 3

    def add_metric(x, value, label):
        val_lbl = ui.Label(frame=(x, 12, col_w, 35))
        val_lbl.text = str(value)
        val_lbl.font = ('<system-heavy>', 28)
        val_lbl.text_color = CONFIG["THEME"]["accent"]
        val_lbl.alignment = ui.ALIGN_CENTER
        summary_card.add_subview(val_lbl)

        desc_lbl = ui.Label(frame=(x, 50, col_w, 20))
        desc_lbl.text = label
        desc_lbl.font = ('<system>', 11)
        desc_lbl.text_color = CONFIG["THEME"]["text_secondary"]
        desc_lbl.alignment = ui.ALIGN_CENTER
        summary_card.add_subview(desc_lbl)

    add_metric(0, stats["total_photos"], "Фото")
    add_metric(col_w, len(stats["objects"]), "Объектов")
    add_metric(col_w * 2, f'{stats["total_size_mb"]}', "МБ")

    # Разделители вертикальные
    sep1 = ui.View(frame=(col_w - 0.5, 15, 1, summary_h - 30))
    sep1.background_color = CONFIG["THEME"]["separator"]
    summary_card.add_subview(sep1)

    sep2 = ui.View(frame=(col_w * 2 - 0.5, 15, 1, summary_h - 30))
    sep2.background_color = CONFIG["THEME"]["separator"]
    summary_card.add_subview(sep2)

    # ── ЗАГОЛОВОК СЕКЦИИ ──
    section_y = nav_h + summary_h + 25
    lbl_section = ui.Label(frame=(20, section_y, sw - 40, 18))
    lbl_section.text = "ПО ОБЪЕКТАМ"
    lbl_section.font = CONFIG["UI"]["FONT_SECTION"]
    lbl_section.text_color = CONFIG["THEME"]["text_secondary"]
    view.add_subview(lbl_section)

    # ── ТАБЛИЦА ОБЪЕКТОВ ──
    class StatsDataSource(ui.ListDataSource):
        def __init__(self, objects):
            names = [o["name"] for o in objects]
            super().__init__(names)
            self.objects = objects

        def tableview_can_delete(self, tv, section, row):
            return False

        def tableview_cell_for_row(self, tv, section, row):
            cell = ui.TableViewCell()
            cell.background_color = CONFIG["THEME"]["bg"]
            cell.selection_style = 'none'

            obj = self.objects[row]
            card_h = 70

            card = CardFactory.create(card_w, card_h)
            card.frame = (mx, 5, card_w, card_h)
            cell.content_view.add_subview(card)

            # Название
            lbl = ui.Label(frame=(15, 8, card_w - 110, 30))
            lbl.text = obj["name"]
            lbl.font = CONFIG["UI"]["FONT_ITEM_TITLE"]
            lbl.text_color = CONFIG["THEME"]["text_primary"]
            lbl.number_of_lines = 2
            card.add_subview(lbl)

            # Детали
            detail_text = f'{obj["count"]} фото · {obj["size_mb"]} МБ · {obj["last_date"]}'
            sub = ui.Label(frame=(15, 40, card_w - 30, 20))
            sub.text = detail_text
            sub.font = CONFIG["UI"]["FONT_ITEM_SUB"]
            sub.text_color = CONFIG["THEME"]["text_secondary"]
            card.add_subview(sub)

            # Счётчик фото справа
            cnt = ui.Label(frame=(card_w - 60, 0, 50, card_h))
            cnt.text = str(obj["count"])
            cnt.font = CONFIG["UI"]["FONT_COUNT"]
            cnt.text_color = CONFIG["THEME"]["success"]
            cnt.alignment = ui.ALIGN_CENTER
            card.add_subview(cnt)

            return cell

    if stats["objects"]:
        ds = StatsDataSource(stats["objects"])
    else:
        ds = StatsDataSource([])

    table_top = section_y + 25
    tv = ui.TableView(frame=(0, table_top, sw, sh - table_top))
    tv.flex = 'WH'
    tv.data_source = ds
    tv.delegate = ds
    tv.background_color = CONFIG["THEME"]["bg"]
    tv.separator_style = 'none'
    tv.row_height = 82

    view.add_subview(tv)

    if not stats["objects"]:
        empty_lbl = ui.Label(frame=(0, table_top + 30, sw, 30))
        empty_lbl.text = "Нет фото — начните съёмку"
        empty_lbl.alignment = ui.ALIGN_CENTER
        empty_lbl.text_color = CONFIG["THEME"]["text_secondary"]
        empty_lbl.font = CONFIG["UI"]["FONT_BODY"]
        view.add_subview(empty_lbl)

    nav_view.push_view(view)
