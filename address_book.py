from __future__ import annotations

from collections import UserDict
from datetime import datetime, date, timedelta
from typing import List, Optional, Dict


class Field:
    """Базовий клас для полів запису. Зберігає тільки value і текстове подання."""

    def __init__(self, value):
        self.value = value

    def __str__(self) -> str:  # pragma: no cover
        return str(self.value)


class Name(Field):
    """Обов'язкове поле імені контакту."""
    pass


class Phone(Field):
    """Поле номера телефону з валідацією (рівно 10 цифр)."""

    def __init__(self, value: str):
        digits = ''.join(ch for ch in str(value) if ch.isdigit())
        if len(digits) != 10:
            raise ValueError("Phone number must contain exactly 10 digits")
        super().__init__(digits)


class Birthday(Field):
    """Поле дня народження у форматі DD.MM.YYYY. Зберігається як date."""

    def __init__(self, value: str):
        try:
            dt = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError as e:
            raise ValueError("Invalid date format. Use DD.MM.YYYY") from e
        super().__init__(dt)

    def __str__(self) -> str:
        return self.value.strftime("%d.%m.%Y")


class Record:
    """Зберігає ім'я (Name), список телефонів (List[Phone]) та необов'язковий Birthday."""

    def __init__(self, name: str):
        self.name: Name = Name(name)
        self.phones: List[Phone] = []
        self.birthday: Optional[Birthday] = None

    # Додавання телефону
    def add_phone(self, phone: str) -> None:
        self.phones.append(Phone(phone))

    # Видалення телефону (за значенням). Повертає True якщо видалено.
    def remove_phone(self, phone: str) -> bool:
        target = self.find_phone(phone)
        if target is None:
            return False
        self.phones.remove(target)
        return True

    # Редагування телефону: old -> new. Повертає True якщо змінено.
    def edit_phone(self, old_phone: str, new_phone: str) -> bool:
        target = self.find_phone(old_phone)
        if target is None:
            return False
        new_phone_obj = Phone(new_phone)  # валідація
        target.value = new_phone_obj.value
        return True

    # Пошук телефону: повертає Phone або None
    def find_phone(self, phone: str) -> Optional[Phone]:
        digits = ''.join(ch for ch in str(phone) if ch.isdigit())
        for p in self.phones:
            if p.value == digits:
                return p
        return None

    # Додати/оновити день народження
    def add_birthday(self, birthday_str: str) -> None:
        self.birthday = Birthday(birthday_str)

    def __str__(self) -> str:  # pragma: no cover
        phones = '; '.join(p.value for p in self.phones) if self.phones else ''
        bday = f", birthday: {self.birthday}" if self.birthday else ''
        return f"Contact name: {self.name.value}, phones: {phones}{bday}"


class AddressBook(UserDict):
    """Книга контактів на базі словника: ключ — ім'я (str), значення — Record."""

    def add_record(self, record: Record) -> None:
        self.data[record.name.value] = record

    def find(self, name: str) -> Optional[Record]:
        return self.data.get(name)

    def delete(self, name: str) -> bool:
        if name in self.data:
            del self.data[name]
            return True
        return False

    # Повертає словник {Weekday: [names,...]} для привітань на наступному тижні
    def get_upcoming_birthdays(self) -> Dict[str, List[str]]:
        today = date.today()
        # Визначаємо наступний понеділок як початок тижня привітань
        days_ahead = (7 - today.weekday()) % 7  # 0=Mon
        start_week = today + timedelta(days=days_ahead or 7)  # саме наступний тиждень
        end_week = start_week + timedelta(days=6)

        result: Dict[str, List[str]] = {}

        def add_to(day: date, name: str):
            weekday = day.strftime("%A")
            result.setdefault(weekday, []).append(name)

        for rec in self.data.values():
            if not rec.birthday:
                continue
            # Наступний ДН (у цьому чи наступному році)
            bday_this_year = rec.birthday.value.replace(year=today.year)
            if bday_this_year < start_week:
                bday_next = rec.birthday.value.replace(year=today.year + 1)
            else:
                bday_next = bday_this_year

            if start_week <= bday_next <= end_week:
                # Перенесення з вихідних на понеділок
                if bday_next.weekday() >= 5:  # 5=Sat, 6=Sun
                    add_to(start_week, rec.name.value)
                else:
                    add_to(bday_next, rec.name.value)

        # Сортуємо за днями тижня у межах вікна
        ordered: Dict[str, List[str]] = {}
        for i in range(7):
            d = start_week + timedelta(days=i)
            wd = d.strftime("%A")
            if wd in result:
                ordered[wd] = sorted(result[wd])
        return ordered
