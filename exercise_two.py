from collections import UserDict
from datetime import datetime, timedelta
from typing import List, Any


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
    # реалізація класу
		pass


def check_number(number: str):
    if len(number) != 10 or not number.isdigit():
        raise Exception("Invalid number - phone numbers should be 10 digits")


class Phone(Field):
    def __init__(self, number):
        check_number(number)
        super().__init__(number)

    def update(self, number):
        check_number(number)
        self.value = number


class Birthday(Field):
    def __init__(self, value):
        try:
            super().__init__(datetime.strptime(value, "%d.%m.%Y").date())
        except ValueError:
            raise Exception("Invalid date format. Use DD.MM.YYYY")

    def fetch_next_birthday(self):
        today_date = datetime.today().date()
        birthday = self.value
        next_birthday = birthday.replace(year=today_date.year)
        if next_birthday < today_date:
            next_birthday = next_birthday.replace(year=today_date.year + 1)
        return next_birthday


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones: List[Phone] = []
        self.birthday: Birthday | None = None

    def __str__(self):
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}, birthday: {self.birthday}"

    def add_phone(self, number):
        self.phones.append(Phone(number))

    def find_phone(self, number) -> Phone | None:
        for p in self.phones:
            if p.value == number:
                return p
        pass

    def edit_phone(self, number, new_phone):
        phone = self.find_phone(number)
        if phone:
            phone.update(new_phone)
        else:
            raise Exception(f"Existing number {number} not found.")

    def remove_phone(self, number):
        phone = self.find_phone(number)
        if phone:
            self.phones.remove(phone)

    def add_birthday(self, date_str: str):
        self.birthday = Birthday(date_str)


class AddressBook(UserDict):

    def add_record(self, record: Record):
        self[record.name.value] = record

    def find(self, search) -> Any | None:
        for name, record in self.data.items():
            if name == search:
                return record
        return None

    def delete(self, param):
        self.data.pop(param, None)

    # Return "celebration" days for people who's birthday falls in next work-week.
    def birthdays(self):
        today_date = datetime.today().date()
        for name, record in self.items():
            if record.birthday:
                next_birthday = record.birthday.fetch_next_birthday()
                days_until_birthday = (next_birthday - today_date).days
                if days_until_birthday < 7:
                    # Weekend birthdays are celebrated the following Monday
                    celebration_delta = 0 if next_birthday.weekday() < 5 else 7 - days_until_birthday
                    celebration_date = next_birthday + timedelta(days=celebration_delta)
                    yield f"{name}: {celebration_date}"


def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return "Please enter a command and arguments."
        except IndexError:
            return "Enter the argument for the command."
        except KeyError:
            return "Contact not found."
        except Exception as e:
            return f"Error: {e}"

    return inner


@input_error
def parse_input(user_input):
    try:
        cmd, *args = user_input.split()
        cmd = cmd.strip().lower()
        return cmd, *args
    except:
        raise ValueError()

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
        record.add_phone(phone)
    return message

@input_error
def fetch_phone(args, book):
    name, *_ = args
    record = book.find(name)
    if record:
        return ", ".join(p.value for p in record.phones)
    else:
        return f"Contact {name} not found."

@input_error
def update_phone(args, book):
    name, phone, new_phone, *_ = args
    record = book.find(name)
    if record:
        record.edit_phone(phone, new_phone)
        return "Phone updated."
    else:
        return f"Contact {name} not found."


def all_contacts(book: AddressBook):
    for name, phone in book.items():
        yield f"{name}: {phone}"

@input_error
def add_birthday(args, book):
    name, birthday, *_ = args
    record = book.find(name)
    if record:
        record.add_birthday(birthday)
        return "Birthday added"
    else:
        return f"Contact {name} not found."

@input_error
def show_birthday(args, book):
    name, *_ = args
    record = book.find(name)
    if record:
        return record.birthday
    else:
        return f"Contact {name} not found."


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
            print(update_phone(args, book))
        elif command == "phone":
            print(fetch_phone(args, book))
        elif command == "all":
            for item in all_contacts(book):
                print(item)
        elif command == "add-birthday":
            print(add_birthday(args, book))
        elif command == "show-birthday":
            print(show_birthday(args, book))
        elif command == "birthdays":
            for item in book.birthdays():
                print(item)
        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()
