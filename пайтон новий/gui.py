import FreeSimpleGUI as sg
from datetime import date
from storage import load_tasks, save_tasks, next_id

PRIORITIES = ['low', 'medium', 'high']


def format_task(t):
    """Форматує завдання для відображення у списку."""
    status = '✓' if t['done'] else '✗'
    line = f"{t['id']}. [{status}] {t['title']}"
    if t.get('priority', 'medium') != 'medium':
        line += f"  [{t['priority']}]"
    if t.get('deadline'):
        line += f"  (до {t['deadline']})"
        if not t['done'] and t['deadline'] < date.today().isoformat():
            line += ' ПРОСТРОЧЕНО!'
    return line


def get_selected_task(window, tasks, values):
    """Повертає обраний таск або None."""
    indexes = window['task_list'].get_indexes()
    if not indexes:
        return None
    idx = indexes[0]
    if idx < len(tasks):
        return tasks[idx]
    return None


def refresh_list(window, tasks, filter_text=''):
    """Оновлює список завдань у вікні."""
    if filter_text.strip():
        filtered = [t for t in tasks if filter_text.lower() in t['title'].lower()]
    else:
        filtered = tasks
    display = [format_task(t) for t in filtered]
    window['task_list'].update(values=display)


def build_layout():
    """Створює layout вікна."""
    sg.theme('LightBlue2')

    top_frame = sg.Frame('Додати / Редагувати', [
        [sg.Text('Текст:'), sg.Input(key='title_input', size=(40, 1)),
         sg.Button('Додати', key='add')],
    ])

    action_frame = sg.Frame('Дії', [
        [sg.Button('Виконано', key='done'), sg.Button('Не виконано', key='undone'),
         sg.Button('Редагувати', key='edit'), sg.Button('Видалити', key='delete')],
    ])

    priority_frame = sg.Frame('Пріоритет / Дедлайн', [
        [sg.Text('Пріоритет:'),
         sg.Combo(PRIORITIES, default_value='medium', key='priority_combo', size=(10, 1)),
         sg.Button('Встановити', key='set_priority')],
        [sg.Text('Дедлайн:'),
         sg.Input(key='deadline_input', size=(12, 1)),
         sg.Button('Встановити', key='set_deadline'),
         sg.Button('Очистити', key='clear_deadline')],
    ])

    search_frame = sg.Frame('Пошук', [
        [sg.Input(key='search_input', size=(30, 1)),
         sg.Button('Шукати', key='search'),
         sg.Button('Скинути', key='reset_search')],
    ])

    list_frame = sg.Frame('Завдання', [
        [sg.Listbox(values=[], key='task_list', size=(60, 12),
                     enable_events=True, font=('Consolas', 11))],
    ])

    bottom_frame = [
        sg.Button('Сортувати', key='sort'),
        sg.Button('Тільки активні', key='pending'),
        sg.Button('Статистика', key='stats'),
        sg.Button('Очистити виконані', key='clear_done'),
        sg.Button('Експорт .txt', key='export'),
        sg.Button('Вихід', key='exit'),
    ]

    layout = [
        [top_frame],
        [list_frame],
        [action_frame, priority_frame],
        [search_frame],
        bottom_frame,
    ]
    return layout


def main():
    layout = build_layout()
    window = sg.Window('TaskHub GUI', layout, font=('Helvetica', 13), finalize=True)

    tasks = load_tasks()
    refresh_list(window, tasks)
    current_filter = ''
    show_only_pending = False

    while True:
        event, values = window.read()

        if event in (sg.WIN_CLOSED, 'exit'):
            break

        # --- Додати завдання ---
        if event == 'add':
            title = values['title_input'].strip()
            if not title:
                sg.popup_error('Введіть текст завдання!')
                continue
            tasks.append({
                'id': next_id(tasks),
                'title': title,
                'done': False,
                'priority': 'medium',
                'deadline': None
            })
            save_tasks(tasks)
            window['title_input'].update('')
            refresh_list(window, tasks, current_filter)

        # --- Клік по списку: заповнити поля ---
        elif event == 'task_list':
            t = get_selected_task(window, tasks, values)
            if t:
                window['title_input'].update(t['title'])
                window['priority_combo'].update(t.get('priority', 'medium'))
                window['deadline_input'].update(t.get('deadline') or '')

        # --- Виконано ---
        elif event == 'done':
            t = get_selected_task(window, tasks, values)
            if not t:
                sg.popup_error('Оберіть завдання!')
                continue
            t['done'] = True
            save_tasks(tasks)
            refresh_list(window, tasks, current_filter)

        # --- Не виконано ---
        elif event == 'undone':
            t = get_selected_task(window, tasks, values)
            if not t:
                sg.popup_error('Оберіть завдання!')
                continue
            t['done'] = False
            save_tasks(tasks)
            refresh_list(window, tasks, current_filter)

        # --- Редагувати ---
        elif event == 'edit':
            t = get_selected_task(window, tasks, values)
            if not t:
                sg.popup_error('Оберіть завдання!')
                continue
            new_title = values['title_input'].strip()
            if not new_title:
                sg.popup_error('Введіть новий текст!')
                continue
            t['title'] = new_title
            save_tasks(tasks)
            window['title_input'].update('')
            refresh_list(window, tasks, current_filter)

        # --- Видалити ---
        elif event == 'delete':
            t = get_selected_task(window, tasks, values)
            if not t:
                sg.popup_error('Оберіть завдання!')
                continue
            confirm = sg.popup_yes_no(f'Видалити "{t["title"]}"?')
            if confirm == 'Yes':
                tasks = [x for x in tasks if x['id'] != t['id']]
                save_tasks(tasks)
                refresh_list(window, tasks, current_filter)

        # --- Встановити пріоритет ---
        elif event == 'set_priority':
            t = get_selected_task(window, tasks, values)
            if not t:
                sg.popup_error('Оберіть завдання!')
                continue
            priority = values['priority_combo']
            if priority not in PRIORITIES:
                sg.popup_error('Невірний пріоритет!')
                continue
            t['priority'] = priority
            save_tasks(tasks)
            refresh_list(window, tasks, current_filter)

        # --- Встановити дедлайн ---
        elif event == 'set_deadline':
            t = get_selected_task(window, tasks, values)
            if not t:
                sg.popup_error('Оберіть завдання!')
                continue
            deadline = values['deadline_input'].strip()
            if not deadline:
                sg.popup_error('Введіть дату у форматі РРРР-ММ-ДД!')
                continue
            try:
                from datetime import datetime
                datetime.strptime(deadline, '%Y-%m-%d')
            except ValueError:
                sg.popup_error('Невірний формат дати!\nВикористовуйте РРРР-ММ-ДД')
                continue
            t['deadline'] = deadline
            save_tasks(tasks)
            refresh_list(window, tasks, current_filter)

        # --- Очистити дедлайн ---
        elif event == 'clear_deadline':
            t = get_selected_task(window, tasks, values)
            if not t:
                sg.popup_error('Оберіть завдання!')
                continue
            t['deadline'] = None
            save_tasks(tasks)
            window['deadline_input'].update('')
            refresh_list(window, tasks, current_filter)

        # --- Пошук ---
        elif event == 'search':
            current_filter = values['search_input'].strip()
            if not current_filter:
                sg.popup_error('Введіть текст для пошуку!')
                continue
            refresh_list(window, tasks, current_filter)

        # --- Скинути пошук ---
        elif event == 'reset_search':
            current_filter = ''
            show_only_pending = False
            window['search_input'].update('')
            tasks = load_tasks()
            refresh_list(window, tasks)

        # --- Сортувати за пріоритетом ---
        elif event == 'sort':
            order = {'high': 0, 'medium': 1, 'low': 2}
            tasks.sort(key=lambda t: order.get(t.get('priority', 'medium'), 1))
            save_tasks(tasks)
            refresh_list(window, tasks, current_filter)

        # --- Тільки активні ---
        elif event == 'pending':
            show_only_pending = not show_only_pending
            if show_only_pending:
                filtered = [t for t in tasks if not t['done']]
                display = [format_task(t) for t in filtered]
                window['task_list'].update(values=display)
            else:
                refresh_list(window, tasks, current_filter)

        # --- Статистика ---
        elif event == 'stats':
            total = len(tasks)
            done_count = sum(1 for t in tasks if t['done'])
            percent = round(done_count / total * 100) if total else 0
            overdue = sum(1 for t in tasks if not t['done'] and t.get('deadline')
                          and t['deadline'] < date.today().isoformat())
            msg = (f'Всього завдань: {total}\n'
                   f'Виконано: {done_count} ({percent}%)\n'
                   f'Залишилось: {total - done_count}\n'
                   f'Прострочено: {overdue}')
            sg.popup('Статистика', msg)

        # --- Очистити виконані ---
        elif event == 'clear_done':
            done_count = sum(1 for t in tasks if t['done'])
            if done_count == 0:
                sg.popup('Немає виконаних завдань для видалення.')
                continue
            confirm = sg.popup_yes_no(f'Видалити {done_count} виконаних завдань?')
            if confirm == 'Yes':
                tasks = [t for t in tasks if not t['done']]
                save_tasks(tasks)
                refresh_list(window, tasks, current_filter)

        # --- Експорт ---
        elif event == 'export':
            filename = sg.popup_get_file('Зберегти як', save_as=True,
                                          default_extension='.txt',
                                          file_types=(('Text', '*.txt'),))
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    for t in tasks:
                        status = '✓' if t['done'] else '✗'
                        f.write(f"{t['id']}. [{status}] {t['title']}\n")
                sg.popup(f'Експортовано {len(tasks)} завдань у {filename}')

    window.close()


if __name__ == '__main__':
    main()
