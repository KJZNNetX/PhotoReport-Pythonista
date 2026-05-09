# screen_main.py — Главный экран (список объектов)
import ui
import console
from datetime import datetime
from settings import CONFIG
from data import DB
from ui_shared import (
    ModernObjectDataSource, get_screen_width, create_navbar
)
from screen_editor import show_editor
from screen_settings import show_settings
from screen_tasklist import show_task_list
from screen_stats import show_stats


class MainScreenController:
    def __init__(self, nav_view):
        self.nav = nav_view
        self.all_obj_list = DB.get_all_objects()
        self.filtered_obj_list = list(self.all_obj_list)
        self.setup_view()

    def setup_view(self):
        sw = get_screen_width()
        _, sh = ui.get_screen_size()

        self.view = ui.View(frame=(0, 0, sw, sh))
        self.view.background_color = CONFIG["THEME"]["bg"]
        self.view.name = "Главная"
        self.view.flex = 'WH'

        # ── ШАПКА ──
        header_h = CONFIG["UI"]["NAV_H_MAIN"]
        safe_top = CONFIG["UI"]["SAFE_AREA_TOP"]
        content_y = safe_top + 5

        header = ui.View(frame=(0, 0, sw, header_h))
        header.background_color = CONFIG["THEME"]["bg"]
        header.flex = 'W'

        # Кнопка "Закрыть"
        btn_exit = ui.Button(frame=(15, content_y, 36, 36))
        btn_exit.image = ui.Image.named('iob:close_round_32')
        btn_exit.tint_color = CONFIG["THEME"]["danger"]
        btn_exit.action = lambda s: self.nav.close()
        header.add_subview(btn_exit)

        # Дата
        lbl_date = ui.Label(frame=(60, content_y - 3, sw - 160, 15))
        lbl_date.text = datetime.now().strftime("%d.%m.%Y")
        lbl_date.font = ('<system-bold>', 11)
        lbl_date.text_color = CONFIG["THEME"]["text_secondary"]
        header.add_subview(lbl_date)

        # Заголовок
        lbl_title = ui.Label(frame=(60, content_y + 12, 200, 30))
        lbl_title.text = "Объекты"
        lbl_title.font = CONFIG["UI"]["FONT_HEADER"]
        lbl_title.text_color = "white"
        header.add_subview(lbl_title)

        # Кнопка "Статистика"
        btn_stats = ui.Button(frame=(sw - 100, content_y, 36, 36))
        btn_stats.image = ui.Image.named('iob:stats_bars_32')
        btn_stats.tint_color = CONFIG["THEME"]["text_secondary"]
        btn_stats.flex = 'L'
        btn_stats.action = lambda s: show_stats(self.nav)
        header.add_subview(btn_stats)

        # Кнопка "Настройки"
        btn_gear = ui.Button(frame=(sw - 55, content_y, 36, 36))
        btn_gear.image = ui.Image.named('iob:ios7_gear_32')
        btn_gear.tint_color = CONFIG["THEME"]["text_secondary"]
        btn_gear.flex = 'L'
        btn_gear.action = lambda s: show_settings(self.nav)
        header.add_subview(btn_gear)

        # Поиск
        search_y = content_y + 48
        search_bg = ui.View(frame=(15, search_y, sw - 30, 38))
        search_bg.background_color = CONFIG["THEME"]["card_bg"]
        search_bg.corner_radius = 10
        search_bg.flex = 'W'
        header.add_subview(search_bg)

        self.search_bar = ui.TextField(frame=(10, 0, search_bg.width - 20, 38))
        self.search_bar.placeholder = '🔍 Поиск...'
        self.search_bar.background_color = CONFIG["THEME"]["card_bg"]
        self.search_bar.text_color = 'white'
        self.search_bar.tint_color = CONFIG["THEME"]["accent"]
        self.search_bar.bordered = False
        self.search_bar.clear_button_mode = 'always'
        self.search_bar.keyboard_appearance = 'dark'
        self.search_bar.delegate = self
        self.search_bar.flex = 'W'
        search_bg.add_subview(self.search_bar)

        # Разделитель
        sep = ui.View(frame=(0, header_h - 1, sw, 1))
        sep.background_color = CONFIG["THEME"]["separator"]
        sep.flex = 'W'
        header.add_subview(sep)

        self.view.add_subview(header)

        # ── ТАБЛИЦА ──
        self.obj_tv = ui.TableView(frame=(0, header_h, sw, sh - header_h))
        self.obj_tv.flex = 'WH'
        self.obj_tv.background_color = CONFIG["THEME"]["bg"]
        self.obj_tv.separator_style = 'none'
        self.obj_tv.row_height = CONFIG["UI"]["ROW_HEIGHT"]

        self.obj_source = ModernObjectDataSource(
            self.filtered_obj_list,
            select_callback=lambda name: show_task_list(self.nav, name),
            edit_callback=lambda name: show_editor(self.nav, name, self.refresh_data),
            delete_callback=self.delete_object,
        )
        self.obj_tv.data_source = self.obj_source
        self.obj_tv.delegate = self.obj_source
        self.view.add_subview(self.obj_tv)

        # ── FAB (Floating Action Button) ──
        fab_size = 56
        self.fab = ui.Button(frame=(
            sw - fab_size - 20,
            sh - fab_size - 30,
            fab_size, fab_size
        ))
        self.fab.background_color = CONFIG["THEME"]["accent"]
        self.fab.tint_color = 'white'
        self.fab.image = ui.Image.named('iob:plus_32')
        self.fab.corner_radius = fab_size / 2
        self.fab.flex = 'TL'
        self.fab.action = lambda s: show_editor(
            self.nav, update_callback=self.refresh_data
        )

        # Тень через objc_util (опционально, не крашит если нет)
        try:
            from objc_util import ObjCInstance, CGSize
            layer = ObjCInstance(self.fab).layer()
            layer.setShadowOpacity_(0.4)
            layer.setShadowRadius_(6)
            layer.setShadowOffset_(CGSize(0, 3))
        except Exception:
            pass

        self.view.add_subview(self.fab)

    # ── ЛОГИКА ──

    def refresh_data(self):
        """Обновить список объектов"""
        self.all_obj_list = DB.get_all_objects()
        self.textfield_did_change(self.search_bar)

    def textfield_did_change(self, textfield):
        """Фильтрация по поиску"""
        query = textfield.text.lower()
        if query:
            self.filtered_obj_list = [x for x in self.all_obj_list if query in x.lower()]
        else:
            self.filtered_obj_list = list(self.all_obj_list)
        self.obj_source.items = self.filtered_obj_list
        self.obj_tv.reload_data()

    def textfield_should_return(self, textfield):
        textfield.end_editing()
        return True

    def delete_object(self, object_name):
        """Удаление объекта с подтверждением"""
        try:
            ans = console.alert(
                "Удаление",
                f"Удалить «{object_name}»?",
                "Удалить", "Отмена",
                hide_cancel_button=True
            )
            if ans == 1:
                if DB.delete_object(object_name):
                    # ФИКС: Удаляем папку с фото, чтобы не засорять память
                    try:
                        import shutil
                        import os
                        from logic import get_object_root_folder
                        folder = get_object_root_folder(object_name)
                        if os.path.exists(folder):
                            shutil.rmtree(folder, ignore_errors=True)
                    except Exception as e:
                        print("Ошибка удаления папки:", e)
                    self.refresh_data()
        except KeyboardInterrupt:
            pass

    def get_view(self):
        return self.view
