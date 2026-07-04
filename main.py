#!/usr/bin/env python3
"""Система учёта заявок — консольное приложение для менеджера."""

from __future__ import annotations

import sys
from typing import Optional

import auth
import database as db


def clear_screen() -> None:
    print("\n" * 2)


def read_line(prompt: str, required: bool = True) -> str:
    while True:
        value = input(prompt).strip()
        if value or not required:
            return value
        print("Поле не может быть пустым.")


def read_int(prompt: str) -> Optional[int]:
    while True:
        raw = input(prompt).strip()
        if raw.lower() in {"0", "q", "отмена"}:
            return None
        if raw.isdigit():
            return int(raw)
        print("Введите число или 0 для отмены.")


def format_application(row) -> str:
    return (
        f"ID: {row['id']}\n"
        f"  ФИО: {row['client_name']}\n"
        f"  Телефон: {row['phone']}\n"
        f"  Проект: {row['project']}\n"
        f"  Комментарий: {row['comment'] or '—'}\n"
        f"  Статус: {row['status']}\n"
        f"  Дата создания: {row['created_at']}"
    )


def print_applications(rows) -> None:
    if not rows:
        print("\nЗаявки не найдены.")
        return

    print(f"\nНайдено заявок: {len(rows)}\n")
    print("-" * 50)
    for row in rows:
        print(format_application(row))
        print("-" * 50)


def login() -> bool:
    print("=" * 50)
    print("  СИСТЕМА УЧЁТА ЗАЯВОК")
    print("=" * 50)
    print(f"Тестовый вход: {auth.DEFAULT_USERNAME} / {auth.DEFAULT_PASSWORD}\n")

    for attempt in range(3, 0, -1):
        username = read_line("Логин: ")
        password = read_line("Пароль: ")
        if db.verify_user(username, auth.hash_password(password)):
            print("\nВход выполнен успешно.")
            return True
        print(f"Неверный логин или пароль. Осталось попыток: {attempt - 1}")

    print("Доступ заблокирован.")
    return False


def add_application() -> None:
    print("\n--- Добавление заявки ---")
    client_name = read_line("ФИО клиента: ")
    phone = read_line("Телефон: ")
    project = read_line("Интересующий проект дома: ")
    comment = read_line("Комментарий (необязательно): ", required=False)

    app_id = db.create_application(client_name, phone, project, comment)
    print(f"\nЗаявка #{app_id} успешно создана со статусом «Новая».")


def list_all() -> None:
    print("\n--- Список заявок ---")
    print_applications(db.list_applications())


def search() -> None:
    print("\n--- Поиск заявки ---")
    query = read_line("Введите ФИО, телефон, проект или фрагмент комментария: ")
    print_applications(db.search_applications(query))


def edit_application() -> None:
    print("\n--- Изменение данных заявки ---")
    app_id = read_int("ID заявки (0 — отмена): ")
    if app_id is None:
        return

    row = db.get_application(app_id)
    if row is None:
        print(f"Заявка #{app_id} не найдена.")
        return

    print("\nТекущие данные:")
    print(format_application(row))
    print("\nВведите новые значения (Enter — оставить без изменений):")

    client_name = input(f"ФИО [{row['client_name']}]: ").strip() or row["client_name"]
    phone = input(f"Телефон [{row['phone']}]: ").strip() or row["phone"]
    project = input(f"Проект [{row['project']}]: ").strip() or row["project"]
    comment = input(f"Комментарий [{row['comment']}]: ").strip()
    if comment == "":
        comment = row["comment"]

    if db.update_application(app_id, client_name, phone, project, comment):
        print(f"\nЗаявка #{app_id} обновлена.")
    else:
        print("Не удалось обновить заявку.")


def change_status() -> None:
    print("\n--- Изменение статуса заявки ---")
    app_id = read_int("ID заявки (0 — отмена): ")
    if app_id is None:
        return

    row = db.get_application(app_id)
    if row is None:
        print(f"Заявка #{app_id} не найдена.")
        return

    print("\nТекущая заявка:")
    print(format_application(row))
    print("\nДоступные статусы:")
    for index, status in enumerate(db.STATUSES, start=1):
        marker = " ← текущий" if status == row["status"] else ""
        print(f"  {index}. {status}{marker}")

    choice = read_int("\nВыберите номер статуса (0 — отмена): ")
    if choice is None or choice < 1 or choice > len(db.STATUSES):
        print("Операция отменена.")
        return

    new_status = db.STATUSES[choice - 1]
    if db.update_status(app_id, new_status):
        print(f"\nСтатус заявки #{app_id} изменён на «{new_status}».")
    else:
        print("Не удалось изменить статус.")


def main_menu() -> None:
    while True:
        print("\n" + "=" * 50)
        print("  ГЛАВНОЕ МЕНЮ")
        print("=" * 50)
        print("  1. Список заявок")
        print("  2. Добавить заявку")
        print("  3. Найти заявку")
        print("  4. Изменить данные заявки")
        print("  5. Изменить статус заявки")
        print("  0. Выход")
        print("=" * 50)

        choice = input("Выберите пункт: ").strip()

        actions = {
            "1": list_all,
            "2": add_application,
            "3": search,
            "4": edit_application,
            "5": change_status,
            "0": None,
        }

        if choice == "0":
            print("\nРабота завершена. До свидания.")
            break

        action = actions.get(choice)
        if action is None:
            print("Неверный пункт меню.")
            continue

        action()
        input("\nНажмите Enter для продолжения...")


def main() -> int:
    db.init_db(auth.DEFAULT_USERNAME, auth.hash_password(auth.DEFAULT_PASSWORD))

    if not login():
        return 1

    main_menu()
    return 0


if __name__ == "__main__":
    sys.exit(main())
