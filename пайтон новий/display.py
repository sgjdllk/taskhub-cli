from datetime import date
from storage import load_tasks


def print_task(t):
    status = '✓' if t['done'] else '✗'
    line = f"{t['id']}. [{status}] {t['title']}"
    if t.get('priority', 'medium') != 'medium':
        line += f"  [{t['priority']}]"
    if t.get('deadline'):
        line += f"  (до {t['deadline']})"
        if not t['done'] and t['deadline'] < date.today().isoformat():
            line += ' ПРОСТРОЧЕНО!'
    print(line)


def show_tasks():
    tasks = load_tasks()
    if not tasks:
        print('Список завдань порожній.')
        return
    for t in tasks:
        print_task(t)


def stats():
    tasks = load_tasks()
    total = len(tasks)
    done = sum(1 for t in tasks if t['done'])
    percent = round(done / total * 100) if total else 0
    overdue = sum(1 for t in tasks if not t['done'] and t.get('deadline')
                  and t['deadline'] < date.today().isoformat())
    print(f'Всього завдань: {total}')
    print(f'Виконано: {done} ({percent}%)')
    print(f'Залишилось: {total - done}')
    print(f'Прострочено: {overdue}')


def export_txt(filename):
    if not filename.strip():
        filename = 'tasks.txt'
    tasks = load_tasks()
    with open(filename, 'w', encoding='utf-8') as f:
        for t in tasks:
            status = '✓' if t['done'] else '✗'
            f.write(f"{t['id']}. [{status}] {t['title']}\n")
    print(f'Експортовано {len(tasks)} завдань у файл {filename}.')


def help_menu():
    print('Команди:')
    print('  add <текст>              — додати завдання')
    print('  show                     — показати всі завдання')
    print('  edit <id> <текст>        — редагувати завдання')
    print('  done <id>                — позначити виконаним')
    print('  undone <id>              — зняти позначку виконання')
    print('  delete <id>              — видалити завдання')
    print('  search <текст>           — пошук завдань')
    print('  priority <id> <low|medium|high> — встановити пріоритет')
    print('  deadline <id> <РРРР-ММ-ДД>      — встановити дедлайн')
    print('  pending                  — тільки невиконані')
    print('  sort                     — сортувати за пріоритетом')
    print('  stats                    — статистика')
    print('  clear                    — видалити всі виконані')
    print('  export [файл]            — експорт у .txt')
    print('  help                     — допомога')
    print('  exit                     — вийти')