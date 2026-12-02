import json
import os

FILE_NAME = os.path.join(os.path.dirname(__file__), "contacts.json")


def load_contacts():
    if not os.path.exists(FILE_NAME):
        return {}
    with open(FILE_NAME, "r") as file:
        return json.load(file)


def save_contacts(contacts):
    with open(FILE_NAME, "w") as file:
        json.dump(contacts, file, indent=4)


def add_contact(contacts):
    name = input("Name: ").strip()
    if name == "":
        print("Name cannot be empty.")
        return
    phone = input("Phone: ").strip()
    if not phone.isdigit():
        print("Phone must contain digits only.")
        return
    contacts[name] = phone
    save_contacts(contacts)
    print(f"Saved {name}.")


def search_contacts(contacts):
    query = input("Search name (press Enter to cancel): ").strip().lower()
    if query == "":
        print("Search cancelled.")
        return
    found = False
    for name, phone in contacts.items():
        if query in name.lower():
            print(f"{name}: {phone}")
            found = True
    if not found:
        print("No contact found.")


def delete_contact(contacts):
    name = input("Name to delete: ").strip().lower()
    for saved_name in list(contacts):
        if saved_name.lower() == name:
            del contacts[saved_name]
            save_contacts(contacts)
            print(f"Deleted {saved_name}.")
            return
    print("Contact not found.")


def list_contacts(contacts):
    if len(contacts) == 0:
        print("No contacts saved yet.")
        return
    print(f"{'Name':<20}{'Phone':<15}")
    for name, phone in contacts.items():
        print(f"{name:<20}{phone:<15}")


contacts = load_contacts()

while True:
    print("\n1. Add contact")
    print("2. Search contact")
    print("3. Delete contact")
    print("4. List all contacts")
    print("5. Quit")
    choice = input("Choose: ").strip()

    if choice == "1":
        add_contact(contacts)
    elif choice == "2":
        search_contacts(contacts)
    elif choice == "3":
        delete_contact(contacts)
    elif choice == "4":
        list_contacts(contacts)
    elif choice == "5":
        print("Goodbye!")
        break
    else:
        print("Invalid choice.")
