from datetime import date, datetime
from storage import load_tasks, save_tasks, next_id

PRIORITIES = ['low', 'medium', 'high']


def add_task(title):
    if not title.strip():
        print('Помилка: порожній текст завдання!')
        return
    tasks = load_tasks()
    tasks.append({'id': next_id(tasks), 'title': title, 'done': False,
                  'priority': 'medium', 'deadline': None})
    save_tasks(tasks)
    print(f'Завдання додано: {title}')


def edit_task(task_id, new_title):
    tasks = load_tasks()
    if not new_title.strip():
        print('Помилка: порожній текст!')
        return
    for t in tasks:
        if t['id'] == task_id:
            t['title'] = new_title
            save_tasks(tasks)
            print(f'Завдання {task_id} оновлено.')
            return
    print(f'Помилка: завдання {task_id} не знайдено!')


def done_task(task_id):
    tasks = load_tasks()
    for t in tasks:
        if t['id'] == task_id:
            t['done'] = True
            save_tasks(tasks)
            print(f'Завдання {task_id} виконано!')
            return
    print(f'Помилка: завдання {task_id} не знайдено!')


def undone_task(task_id):
    tasks = load_tasks()
    for t in tasks:
        if t['id'] == task_id:
            t['done'] = False
            save_tasks(tasks)
            print(f'Завдання {task_id} знову активне.')
            return
    print(f'Помилка: завдання {task_id} не знайдено!')


def delete_task(task_id):
    tasks = load_tasks()
    new_tasks = [t for t in tasks if t['id'] != task_id]
    if len(new_tasks) == len(tasks):
        print(f'Помилка: завдання {task_id} не знайдено!')
        return
    save_tasks(new_tasks)
    print(f'Завдання {task_id} видалено.')


def search_tasks(text):
    if not text.strip():
        print('Помилка: введіть текст для пошуку!')
        return
    from display import print_task
    found = [t for t in load_tasks() if text.lower() in t['title'].lower()]
    if not found:
        print(f'Нічого не знайдено за запитом "{text}".')
        return
    for t in found:
        print_task(t)


def set_priority(task_id, priority):
    if priority not in PRIORITIES:
        print('Помилка: пріоритет має бути low, medium або high!')
        return
    tasks = load_tasks()
    for t in tasks:
        if t['id'] == task_id:
            t['priority'] = priority
            save_tasks(tasks)
            print(f'Пріоритет завдання {task_id}: {priority}.')
            return
    print(f'Помилка: завдання {task_id} не знайдено!')


def set_deadline(task_id, deadline):
    try:
        datetime.strptime(deadline, '%Y-%m-%d')
    except ValueError:
        print('Помилка: дата має бути у форматі РРРР-ММ-ДД (напр. 2026-10-25)!')
        return
    tasks = load_tasks()
    for t in tasks:
        if t['id'] == task_id:
            t['deadline'] = deadline
            save_tasks(tasks)
            print(f'Дедлайн завдання {task_id}: {deadline}.')
            return
    print(f'Помилка: завдання {task_id} не знайдено!')


def show_pending():
    from display import print_task
    tasks = [t for t in load_tasks() if not t['done']]
    if not tasks:
        print('Усі завдання виконано!')
        return
    for t in tasks:
        print_task(t)


def sort_tasks():
    from display import print_task
    tasks = load_tasks()
    if not tasks:
        print('Список завдань порожній.')
        return
    order = {'high': 0, 'medium': 1, 'low': 2}
    for t in sorted(tasks, key=lambda t: order.get(t.get('priority', 'medium'), 1)):
        print_task(t)


def clear_done():
    tasks = load_tasks()
    left = [t for t in tasks if not t['done']]
    save_tasks(left)
    print(f'Видалено виконаних завдань: {len(tasks) - len(left)}.')