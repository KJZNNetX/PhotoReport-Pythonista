# screen_work.py — Экран съёмки (camera loop)
import ui
import threading
import time
import photos
import console
from settings import CONFIG
from logic import process_and_save, export_to_zip
from ui_shared import (
    create_navbar, ModernWorkDataSource,
    get_screen_width, get_selected_row_index, pop_to_root
)


def show_work_screen(nav_view, object_name, items):
    """
    Экран съёмки.
    Тап по оборудованию → камера (циклически до отмены).
    Кнопка «Галерея» → просмотр фото.
    Кнопка «Финиш» → ZIP-экспорт + возврат на главную.
    """
    sw = get_screen_width()
    _, sh = ui.get_screen_size()
    work_items = [
        {'title': f"{i+1}. {name}", 'real': name, 'n': i+1, 'cnt': 0}
        for i, name in enumerate(items)
    ]

    view = ui.View(frame=(0, 0, sw, sh))
    view.name = "Съёмка"
    view.background_color = CONFIG["THEME"]["bg"]
    view.flex = 'WH'

    # ── СЧЁТЧИК В ШАПКЕ ──
    total_label = ui.Label()
    total_label.text = "Всего: 0"
    total_label.font = ('<system-bold>', 13)
    total_label.text_color = CONFIG["THEME"]["success"]
    total_label.alignment = ui.ALIGN_CENTER

    def update_total():
        total = sum(item['cnt'] for item in work_items)
        total_label.text = f"Всего: {total}"

    # ── КНОПКИ НАВИГАЦИИ ──
    def finish_action(s):
        # Блокируем кнопку, чтобы не нажали дважды
        s.enabled = False
        console.hud_alert("Готовим ZIP...", "success", 1.0)
        
        # Плавно закрываем 2 экрана подряд с помощью рекурсивной функции
        pop_to_root(nav_view, levels=2)
        
        # Даем время на анимации и запускаем архивацию
        ui.delay(lambda: export_to_zip(object_name), 0.8)

    def gallery_action(s):
        from screen_gallery import show_gallery
        show_gallery(nav_view, object_name, work_items, tv)

    nav_h = create_navbar(
        nav_view, view, f"Съёмка: {object_name}",
        right_btn_text="Финиш",
        right_btn_action=finish_action,
        right_btn2_img='iob:images_32',
        right_btn2_action=gallery_action,
    )

    # Счётчик под навбаром
    total_label.frame = (15, nav_h + 3, sw - 30, 20)
    view.add_subview(total_label)

    # ── ТАБЛИЦА ──
    ds = ModernWorkDataSource(work_items)
    table_top = nav_h + 28
    tv = ui.TableView(frame=(0, table_top, sw, view.height - table_top))
    tv.flex = 'WH'
    tv.data_source = ds
    tv.delegate = ds
    tv.background_color = CONFIG["THEME"]["bg"]
    tv.separator_style = 'none'
    tv.row_height = CONFIG["UI"]["ROW_HEIGHT"]

    # ── CAMERA LOOP (в отдельном потоке) ──
    def camera_loop(item):
        """Циклическая съёмка: камера открывается снова после каждого снимка"""
        while True:
            if not tv.on_screen:
                break
            try:
                img = photos.capture_image()
                if img is None:
                    break  # Пользователь нажал «Отмена» в камере

                success = process_and_save(img, object_name, item['real'], item['n'])
                if success:
                    item['cnt'] += 1
                    def refresh():
                        if tv.on_screen:
                            tv.reload_data()
                            update_total()
                    ui.delay(refresh, 0)

                # Освобождаем память и вызываем сборщик мусора
                del img
                import gc
                gc.collect()

                time.sleep(0.5)  # Пауза между съёмками
            except Exception as e:
                print(f"Camera error: {e}")
                break

    def on_tap(sender):
        row = get_selected_row_index(sender)
        if row < 0:
            return
        item = ds.items[row]
        t = threading.Thread(target=camera_loop, args=(item,))
        t.daemon = True
        t.start()

    ds.action = on_tap

    view.add_subview(tv)
    nav_view.push_view(view)
