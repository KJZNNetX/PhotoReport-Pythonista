# main.py — Точка входа: Фотоотчёт (Pythonista 3)
# ═══════════════════════════════════════════════
#  Запустите этот файл для старта приложения.
#  При каждом запуске модули перезагружаются
#  (importlib.reload) — удобно для отладки.
# ═══════════════════════════════════════════════
import ui
import importlib

# ── ГОРЯЧАЯ ПЕРЕЗАГРУЗКА МОДУЛЕЙ ──
# Порядок важен: сначала без зависимостей, потом зависимые
import settings
import i18n
import data
import logic
import ui_shared
import screen_stats
import screen_gallery
import screen_settings
import screen_editor
import screen_work
import screen_tasklist
import screen_main

importlib.reload(settings)
importlib.reload(i18n)
importlib.reload(data)
importlib.reload(logic)
importlib.reload(ui_shared)
importlib.reload(screen_stats)
importlib.reload(screen_gallery)
importlib.reload(screen_settings)
importlib.reload(screen_editor)
importlib.reload(screen_work)
importlib.reload(screen_tasklist)
importlib.reload(screen_main)

from screen_main import MainScreenController
from settings import CONFIG

# ── ЗАПУСК ──
if __name__ == '__main__':
    import sys
    import time
    
    # Чтобы избежать ошибки "View is already being presented", 
    # закрываем предыдущее запущенное окно, если скрипт перезапускают.
    if hasattr(sys, '_photo_report_nav') and sys._photo_report_nav:
        try:
            sys._photo_report_nav.close()
            time.sleep(0.3)  # Даём время на завершение анимации закрытия
        except Exception:
            pass

    # Создаём NavigationView с пустым корнем
    nav = ui.NavigationView(ui.View())
    nav.navigation_bar_hidden = True
    nav.background_color = CONFIG["THEME"]["bg"]
    
    # Сохраняем ссылку в sys, чтобы закрыть при следующем запуске
    sys._photo_report_nav = nav

    # Создаём главный экран и подставляем в навигацию
    main_ctrl = MainScreenController(nav)
    nav.push_view(main_ctrl.get_view())

    # Полноэкранный запуск
    try:
        nav.present('fullscreen', hide_title_bar=True, orientations=['portrait'])
    except ValueError as e:
        import console
        console.alert("Ошибка UI", f"Если вы видите это, закройте Pythonista (смахните вверх из многозадачности) и запустите заново.\n\nДетали: {e}")
