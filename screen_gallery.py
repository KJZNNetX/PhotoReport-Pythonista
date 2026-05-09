# screen_gallery.py — Галерея фото + редактирование даты
import os
import re
import ui
import console
from datetime import datetime
from settings import CONFIG
from logic import get_photos_for_object, update_photo_date
from ui_shared import create_navbar, CardFactory, get_screen_width, get_selected_row_index


def show_gallery(nav_view, object_name, work_items=None, parent_tv=None):
    """
    Галерея фото для объекта.
    - Миниатюры в списке
    - Полноэкранный просмотр
    - Редактирование даты на фото
    - Удаление фото с подтверждением
    """
    sw = get_screen_width()
    _, sh = ui.get_screen_size()

    files = get_photos_for_object(object_name)

    view = ui.View(frame=(0, 0, sw, sh), name="Галерея", background_color=CONFIG["THEME"]["bg"])
    view.flex = 'WH'

    nav_h = create_navbar(nav_view, view, f"Фото: {object_name}")

    if not files:
        lbl = ui.Label(frame=(0, nav_h + 50, sw, 40))
        lbl.text = "Нет сохранённых фото"
        lbl.alignment = ui.ALIGN_CENTER
        lbl.text_color = CONFIG["THEME"]["text_secondary"]
        lbl.font = CONFIG["UI"]["FONT_BODY"]
        view.add_subview(lbl)
        nav_view.push_view(view)
        return

    # ── ПОЛНОЭКРАННЫЙ ПРОСМОТР ──
    def open_fullscreen(fpath):
        v_full = ui.View(frame=(0, 0, sw, sh), background_color='black')
        v_full.name = "Просмотр"
        v_full.flex = 'WH'

        def edit_date(s):
            """Редактирование даты на фото"""
            try:
                old_dt = datetime.fromtimestamp(
                    os.path.getmtime(fpath)
                ).strftime("%d.%m.%Y %H:%M")
                new_date = console.input_alert(
                    "Изменить дату",
                    "Формат: ДД.ММ.ГГГГ ЧЧ:ММ",
                    old_dt
                )
                if new_date:
                    if update_photo_date(fpath, new_date):
                        # Обновляем preview
                        try:
                            iv.image = ui.Image.from_data(open(fpath, 'rb').read())
                        except Exception:
                            pass
                        console.hud_alert("Дата обновлена", "success", 0.5)
            except KeyboardInterrupt:
                pass
            except Exception as e:
                console.alert("Ошибка", str(e), "OK")

        full_nav_h = create_navbar(
            nav_view, v_full, "Просмотр",
            right_btn_img='iob:compose_32',
            right_btn_action=edit_date
        )

        iv = ui.ImageView(frame=(0, full_nav_h, sw, sh - full_nav_h))
        iv.flex = 'WH'
        iv.content_mode = ui.CONTENT_SCALE_ASPECT_FIT
        try:
            iv.image = ui.Image.from_data(open(fpath, 'rb').read())
        except Exception:
            pass
        v_full.add_subview(iv)

        nav_view.push_view(v_full)

    # ── DATA SOURCE ГАЛЕРЕИ ──
    class PhotoDataSource(ui.ListDataSource):
        def tableview_can_delete(self, tv, section, row):
            return True

        def tableview_delete(self, tv, section, row):
            """Удаление фото с подтверждением"""
            fpath = self.items[row]
            try:
                ans = console.alert(
                    "Удаление фото",
                    f"Удалить {os.path.basename(fpath)}?",
                    "Удалить", "Отмена",
                    hide_cancel_button=True
                )
                if ans != 1:
                    ui.delay(lambda: tv.reload_data(), 0.1)
                    return
            except KeyboardInterrupt:
                ui.delay(lambda: tv.reload_data(), 0.1)
                return

            try:
                os.remove(fpath)
                # Удаляем .orig если есть
                clean_path = fpath + ".orig"
                if os.path.exists(clean_path):
                    os.remove(clean_path)

                # Обновляем счётчики в work_items
                if work_items:
                    fname_lower = os.path.basename(fpath).lower()
                    m = re.match(r'^(\d+)\.', fname_lower)
                    if m:
                        n_val = int(m.group(1))
                        for w_item in work_items:
                            if w_item['n'] == n_val:
                                w_item['cnt'] = max(0, w_item['cnt'] - 1)
                                break

                self.items.pop(row)
                tv.reload_data()

                if parent_tv and parent_tv.on_screen:
                    parent_tv.reload_data()

                console.hud_alert("Удалено", "error", 0.5)
            except Exception as e:
                console.alert("Ошибка удаления", str(e), "OK")

        def tableview_cell_for_row(self, tv, section, row):
            cell = ui.TableViewCell()
            cell.background_color = CONFIG["THEME"]["bg"]
            cell.selection_style = 'none'

            fpath = self.items[row]
            fname = os.path.basename(fpath)

            mx = CONFIG["UI"]["SIDE_MARGIN"]
            card_w = sw - mx * 2
            card_h = 85

            card = CardFactory.create(card_w, card_h)
            card.frame = (mx, 5, card_w, card_h)
            cell.content_view.add_subview(card)

            # Миниатюра
            img_view = ui.ImageView(frame=(8, 8, 70, 70))
            img_view.content_mode = ui.CONTENT_SCALE_ASPECT_FILL
            img_view.corner_radius = 8
            try:
                img_view.image = ui.Image.from_data(open(fpath, 'rb').read())
            except Exception:
                pass
            card.add_subview(img_view)

            # Имя файла
            lbl_name = ui.Label(frame=(90, 10, card_w - 100, 40))
            lbl_name.text = fname
            lbl_name.text_color = 'white'
            lbl_name.font = ('<system-bold>', 13)
            lbl_name.number_of_lines = 2
            card.add_subview(lbl_name)

            # Дата файла
            try:
                mtime = os.path.getmtime(fpath)
                date_str = datetime.fromtimestamp(mtime).strftime("%d.%m.%Y %H:%M")
            except Exception:
                date_str = ""
            lbl_date = ui.Label(frame=(90, 52, card_w - 100, 20))
            lbl_date.text = date_str
            lbl_date.text_color = CONFIG["THEME"]["text_secondary"]
            lbl_date.font = CONFIG["UI"]["FONT_ITEM_SUB"]
            card.add_subview(lbl_date)

            # Невидимая кнопка для открытия
            btn = ui.Button(frame=(0, 0, card_w, card_h))
            btn.action = lambda s, p=fpath: open_fullscreen(p)
            card.add_subview(btn)

            return cell

    ds = PhotoDataSource(files)

    # Информация
    info = ui.Label(frame=(20, nav_h + 3, sw - 40, 18))
    info.text = f"{len(files)} фото · Свайп для удаления"
    info.font = ('<system>', 11)
    info.text_color = CONFIG["THEME"]["text_secondary"]
    info.alignment = ui.ALIGN_CENTER
    view.add_subview(info)

    table_top = nav_h + 25
    tv = ui.TableView(frame=(0, table_top, sw, sh - table_top))
    tv.flex = 'WH'
    tv.data_source = ds
    tv.delegate = ds
    tv.background_color = CONFIG["THEME"]["bg"]
    tv.separator_style = 'none'
    tv.row_height = 95

    view.add_subview(tv)
    nav_view.push_view(view)
