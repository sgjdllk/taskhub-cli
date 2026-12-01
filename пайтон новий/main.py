from tasks import (add_task, edit_task, done_task, undone_task, delete_task,
                   search_tasks, set_priority, set_deadline, show_pending,
                   sort_tasks, clear_done)
from display import show_tasks, stats, export_txt, help_menu


def main():
    print('TaskHub CLI — менеджер завдань')
    help_menu()
    while True:
        try:
            cmd = input('\n> ').strip().split(maxsplit=1)
        except (EOFError, KeyboardInterrupt):
            print('\nВихід.')
            break
        if not cmd:
            continue
        command = cmd[0].lower()
        args = cmd[1] if len(cmd) > 1 else ''

        if command == 'add':
            add_task(args)
        elif command == 'show':
            show_tasks()
        elif command == 'edit':
            parts = args.split(maxsplit=1)
            if len(parts) < 2 or not parts[0].isdigit():
                print('Використання: edit <id> <текст>')
            else:
                edit_task(int(parts[0]), parts[1])
        elif command == 'done':
            if not args.isdigit():
                print('Використання: done <id>')
            else:
                done_task(int(args))
        elif command == 'delete':
            if not args.isdigit():
                print('Використання: delete <id>')
            else:
                delete_task(int(args))
        elif command == 'undone':
            if not args.isdigit():
                print('Використання: undone <id>')
            else:
                undone_task(int(args))
        elif command == 'search':
            search_tasks(args)
        elif command in ('priority', 'deadline'):
            parts = args.split()
            if len(parts) != 2 or not parts[0].isdigit():
                print(f'Використання: {command} <id> <значення>')
            elif command == 'priority':
                set_priority(int(parts[0]), parts[1].lower())
            else:
                set_deadline(int(parts[0]), parts[1])
        elif command == 'pending':
            show_pending()
        elif command == 'sort':
            sort_tasks()
        elif command == 'stats':
            stats()
        elif command == 'clear':
            clear_done()
        elif command == 'export':
            export_txt(args)
        elif command == 'help':
            help_menu()
        elif command == 'exit':
            print('Вихід.')
            break
        else:
            print(f'Невідома команда: {command}. Введіть help.')


if __name__ == '__main__':
    main()