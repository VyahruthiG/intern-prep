import json
import os

from dotenv import load_dotenv

load_dotenv()

FILE_NAME = os.path.join(
    os.path.dirname(__file__),
    os.getenv("CONTACTS_FILE", "contacts.json"),
)


class ContactBook:
    def __init__(self, file_name):
        self.file_name = file_name
        self.contacts = {}
        self.load()

    def load(self):
        try:
            with open(self.file_name, "r") as file:
                self.contacts = json.load(file)
        except FileNotFoundError:
            self.contacts = {}
        except json.JSONDecodeError:
            print("Contacts file is damaged. Starting with an empty book.")
            self.contacts = {}

    def save(self):
        try:
            with open(self.file_name, "w") as file:
                json.dump(self.contacts, file, indent=4)
        except OSError as error:
            print(f"Could not save contacts: {error}")

    def add(self, name, phone):
        name = name.strip()
        phone = phone.strip()
        if name == "":
            raise ValueError("Name cannot be empty.")
        if not phone.isdigit():
            raise ValueError("Phone must contain digits only.")
        self.contacts[name] = phone
        self.save()

    def search(self, query):
        query = query.strip().lower()
        results = {}
        for name, phone in self.contacts.items():
            if query in name.lower():
                results[name] = phone
        return results

    def search_by_phone(self, digits):
        digits = digits.strip()
        results = {}
        for name, phone in self.contacts.items():
            if digits in phone:
                results[name] = phone
        return results

    def delete(self, name):
        name = name.strip().lower()
        for saved_name in list(self.contacts):
            if saved_name.lower() == name:
                del self.contacts[saved_name]
                self.save()
                return True
        return False

    def all(self):
        return self.contacts


def main():
    book = ContactBook(FILE_NAME)

    while True:
        print("\n1. Add contact")
        print("2. Search contact")
        print("3. Delete contact")
        print("4. List all contacts")
        print("5. Search by phone")
        print("6. Quit")
        choice = input("Choose: ").strip()

        if choice == "1":
            name = input("Name: ")
            phone = input("Phone: ")
            try:
                book.add(name, phone)
                print(f"Saved {name.strip()}.")
            except ValueError as error:
                print(error)
        elif choice == "2":
            query = input("Search name (press Enter to cancel): ")
            if query.strip() == "":
                print("Search cancelled.")
                continue
            results = book.search(query)
            if len(results) == 0:
                print("No contact found.")
            for name, phone in results.items():
                print(f"{name}: {phone}")
        elif choice == "3":
            name = input("Name to delete: ")
            if book.delete(name):
                print("Deleted.")
            else:
                print("Contact not found.")
        elif choice == "4":
            contacts = book.all()
            if len(contacts) == 0:
                print("No contacts saved yet.")
            else:
                print(f"{'Name':<20}{'Phone':<15}")
                for name, phone in contacts.items():
                    print(f"{name:<20}{phone:<15}")
        elif choice == "5":
            digits = input("Phone digits to search (press Enter to cancel): ")
            if digits.strip() == "":
                print("Search cancelled.")
                continue
            results = book.search_by_phone(digits)
            if len(results) == 0:
                print("No contact found.")
            for name, phone in results.items():
                print(f"{name}: {phone}")
        elif choice == "6":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()