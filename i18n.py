# i18n.py — Локализация / Localization
# Использование: from i18n import T
# T['key'] — текущий язык
# Usage: from i18n import T
# T['key'] — current language

from data import DB

_STRINGS = {
    'ru': {
        # Главный экран
        'objects':              'Объекты',
        'search_placeholder':   '🔍 Поиск...',
        'delete_title':         'Удаление',
        'delete_confirm':       'Удалить «{}»?',
        'delete_btn':           'Удалить',
        'cancel_btn':           'Отмена',

        # Редактор объекта
        'new_object':           'Новый объект',
        'edit_object':          'Редактировать',
        'object_name':          'Название объекта',
        'object_name_ph':       'Введите название...',
        'template':             'Шаблон',
        'choose_template':      'Выберите шаблон',
        'equipment':            'Оборудование / Точки съёмки',
        'add_item':             'Добавить пункт',
        'add_item_ph':          'Новый пункт...',
        'save':                 'Сохранить',
        'name_empty_err':       'Введите название объекта',
        'saved_ok':             '✅ Сохранено',
        'items_section':        'СПИСОК ПУНКТОВ',

        # Экран задач
        'select_type':          'Выберите тип',

        # Экран съёмки
        'shoot':                'Съёмка',
        'total':                'Всего: {}',
        'finish':               'Финиш',
        'preparing_zip':        'Готовим ZIP...',

        # Галерея
        'gallery':              'Галерея',
        'photo_of':             'Фото: {}',
        'no_photos':            'Нет сохранённых фото',
        'photo_count_swipe':    '{} фото · Свайп для удаления',
        'preview':              'Просмотр',
        'edit_date':            'Изменить дату',
        'date_format_hint':     'Формат: ДД.ММ.ГГГГ ЧЧ:ММ',
        'date_updated':         'Дата обновлена',
        'delete_photo':         'Удаление фото',
        'delete_photo_confirm': 'Удалить {}?',
        'deleted':              'Удалено',
        'error':                'Ошибка',
        'error_delete':         'Ошибка удаления',

        # Статистика
        'statistics':           'Статистика',
        'photos':               'Фото',
        'objects_count':        'Объектов',
        'mb':                   'МБ',
        'by_objects':           'ПО ОБЪЕКТАМ',
        'no_photos_start':      'Нет фото — начните съёмку',
        'photo_detail':         '{} фото · {} МБ · {}',

        # Настройки
        'settings':             'Настройки',
        'tap_select_swipe':     'Нажмите для выбора · Свайп для удаления',
        'cannot_delete_active': 'Нельзя удалить активное',
        'new_resolution':       'Новое разрешение',
        'res_name':             'Название',
        'res_width':            'Ширина (px)',
        'res_height':           'Высота (px)',
        'added':                'Добавлено',
        'dialogs_unavail':      'Модуль dialogs недоступен',
        'selected':             'Выбрано: {}',
        'language':             'Язык / Language',
        'language_section':     'ЯЗЫК / LANGUAGE',
        'resolution_section':   'РАЗРЕШЕНИЕ ФОТО',

        # Шаблоны
        'tpl_empty':            '📋 Пустой объект',
        'tpl_substation':       '🏗️ Подстанция (ПС)',
        'tpl_building':         '🏢 Здание',
        'tpl_electrical':       '🔌 Электрооборудование',
    },
    'en': {
        # Main screen
        'objects':              'Objects',
        'search_placeholder':   '🔍 Search...',
        'delete_title':         'Delete',
        'delete_confirm':       'Delete «{}»?',
        'delete_btn':           'Delete',
        'cancel_btn':           'Cancel',

        # Object editor
        'new_object':           'New Object',
        'edit_object':          'Edit Object',
        'object_name':          'Object Name',
        'object_name_ph':       'Enter name...',
        'template':             'Template',
        'choose_template':      'Choose a template',
        'equipment':            'Equipment / Shot Points',
        'add_item':             'Add Item',
        'add_item_ph':          'New item...',
        'save':                 'Save',
        'name_empty_err':       'Please enter object name',
        'saved_ok':             '✅ Saved',
        'items_section':        'ITEMS LIST',

        # Task list screen
        'select_type':          'Select Type',

        # Work / shooting screen
        'shoot':                'Shooting',
        'total':                'Total: {}',
        'finish':               'Finish',
        'preparing_zip':        'Preparing ZIP...',

        # Gallery
        'gallery':              'Gallery',
        'photo_of':             'Photos: {}',
        'no_photos':            'No saved photos',
        'photo_count_swipe':    '{} photos · Swipe to delete',
        'preview':              'Preview',
        'edit_date':            'Edit Date',
        'date_format_hint':     'Format: DD.MM.YYYY HH:MM',
        'date_updated':         'Date updated',
        'delete_photo':         'Delete Photo',
        'delete_photo_confirm': 'Delete {}?',
        'deleted':              'Deleted',
        'error':                'Error',
        'error_delete':         'Delete error',

        # Statistics
        'statistics':           'Statistics',
        'photos':               'Photos',
        'objects_count':        'Objects',
        'mb':                   'MB',
        'by_objects':           'BY OBJECT',
        'no_photos_start':      'No photos yet — start shooting',
        'photo_detail':         '{} photos · {} MB · {}',

        # Settings
        'settings':             'Settings',
        'tap_select_swipe':     'Tap to select · Swipe to delete',
        'cannot_delete_active': 'Cannot delete active preset',
        'new_resolution':       'New Resolution',
        'res_name':             'Name',
        'res_width':            'Width (px)',
        'res_height':           'Height (px)',
        'added':                'Added',
        'dialogs_unavail':      'dialogs module unavailable',
        'selected':             'Selected: {}',
        'language':             'Язык / Language',
        'language_section':     'ЯЗЫК / LANGUAGE',
        'resolution_section':   'PHOTO RESOLUTION',

        # Templates
        'tpl_empty':            '📋 Empty object',
        'tpl_substation':       '🏗️ Substation',
        'tpl_building':         '🏢 Building',
        'tpl_electrical':       '🔌 Electrical equipment',
    }
}


def _get_lang():
    """Получить текущий язык из БД."""
    try:
        return DB.get_setting('language', 'ru')
    except Exception:
        return 'ru'


class _TranslationProxy:
    """Прокси-объект: T['key'] всегда берёт актуальный язык из БД."""
    def __getitem__(self, key):
        lang = _get_lang()
        strings = _STRINGS.get(lang, _STRINGS['ru'])
        return strings.get(key, _STRINGS['ru'].get(key, key))


T = _TranslationProxy()
