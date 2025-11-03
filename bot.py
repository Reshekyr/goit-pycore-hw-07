from __future__ import annotations

from typing import Callable, Tuple
from address_book import AddressBook, Record


def input_error(func: Callable) -> Callable:
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except KeyError:
            return "Contact not found."
        except ValueError:
            return "Give me correct data, please."
        except IndexError:
            return "Enter enough arguments for this command."
    return inner


def parse_input(user_input: str) -> Tuple[str, ...]:
    if not user_input.strip():
        return ("",)
    cmd, *args = user_input.split()
    return (cmd.strip().lower(), *args)


@input_error
def add_contact(args, book: AddressBook):
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    if phone:
        record.add_phone(phone)  # валідація всередині Phone
    return message


@input_error
def change_contact(args, book: AddressBook):
    name, old_phone, new_phone, *_ = args
    record = book.find(name)
    if record is None:
        raise KeyError
    changed = record.edit_phone(old_phone, new_phone)
    return "Phone updated." if changed else "Old phone not found."


@input_error
def show_phones(args, book: AddressBook):
    (name,) = args
    record = book.find(name)
    if record is None:
        raise KeyError
    if not record.phones:
        return "No phones for this contact."
    return ", ".join(p.value for p in record.phones)


def show_all(book: AddressBook) -> str:
    if not book.data:
        return "No contacts yet."
    lines = []
    for rec in book.data.values():
        phones = ", ".join(p.value for p in rec.phones) if rec.phones else "—"
        bday = rec.birthday.__str__() if rec.birthday else "—"
        lines.append(f"{rec.name.value}: phones: {phones}; birthday: {bday}")
    return "\n".join(lines)


@input_error
def add_birthday(args, book: AddressBook):
    name, bday_str, *_ = args
    record = book.find(name)
    if record is None:
        record = Record(name)
        book.add_record(record)
    record.add_birthday(bday_str)  # валідація у Birthday
    return "Birthday set."


@input_error
def show_birthday(args, book: AddressBook):
    (name,) = args
    record = book.find(name)
    if record is None or record.birthday is None:
        return "Birthday not set."
    return str(record.birthday)


@input_error
def birthdays(args, book: AddressBook):
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No birthdays next week."
    lines = []
    for day, names in upcoming.items():
        lines.append(f"{day}: {', '.join(names)}")
    return "\n".join(lines)


def main():
    book = AddressBook()
    print("Welcome to the assistant bot!")
    while True:
        user_input = input("Enter a command: ")
        command, *args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "phone":
            print(show_phones(args, book))

        elif command == "all":
            print(show_all(book))

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            print(birthdays(args, book))

        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()
