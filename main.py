"""Time Capsule - letters to your future self.  Usage: python main.py [file.json]"""
import sys

from capsule import (Capsule, CapsuleLockedError, find_capsule, format_date,
                     get_today, next_to_unlock, parse_date, plural_days, testing_date)
import storage

MENU = """
===== TIME CAPSULE =====
1. Create a capsule
2. View all capsules
3. Open a capsule
4. Next capsule to unlock
5. Exit"""


def ask_title(capsules):
    while True:
        title = input("Enter title:\n>> ").strip()
        if not title:
            print("Title cannot be empty.")
        elif find_capsule(capsules, title):
            print("A capsule with this title already exists. Choose another title.")
        else:
            return title


def ask_message():
    while True:
        message = input("Enter message:\n>> ").strip()
        if message:
            return message
        print("Message cannot be empty.")


def ask_unlock_date():
    while True:
        text = input("Enter unlock date (DD-MM-YYYY):\n>> ")
        try:
            unlock = parse_date(text)
        except ValueError as err:
            print(err)
            continue
        if unlock < get_today():
            print("The unlock date cannot be in the past.")
        else:
            return unlock


def save(capsules, path):
    try:
        storage.save_capsules(path, capsules)
        return True
    except OSError as err:
        print(f"Could not save the capsules: {err}")
        return False


def create_capsule(capsules, path):
    title = ask_title(capsules)
    message = ask_message()
    unlock = ask_unlock_date()
    capsules.append(Capsule(title, message, unlock))
    if save(capsules, path):
        print("Capsule sealed.")
    else:
        print("Capsule sealed for this session only.")


def view_all(capsules):
    if not capsules:
        print("No capsules yet. Create one with option 1.")
        return
    today = get_today()
    print(f"{'#':>3}  {'Title':<32}{'Unlock date':<13}{'Status':<8}Days left")
    ordered = sorted(capsules, key=lambda c: (c.unlock_date, c.title.casefold()))
    for i, c in enumerate(ordered, 1):
        left = "-" if c.is_ready(today) else str(c.days_remaining(today))
        print(f"{i:>3}  {c.title[:30]:<32}{format_date(c.unlock_date):<13}{c.status(today):<8}{left}")


def open_capsule(capsules):
    title = input("Enter title:\n>> ")
    capsule = find_capsule(capsules, title)
    if capsule is None:
        print("No capsule found with that title. Use option 2 to see all capsules.")
        return
    today = get_today()                      # checked again on every open
    try:
        message = capsule.read_message(today)
    except CapsuleLockedError as err:
        print(f"This capsule is locked. Come back in {plural_days(err.days)}.")
        return
    print(f"\nCapsule : {capsule.title}")
    print(f"Sealed  : {format_date(capsule.created_on)}    Opened: {format_date(today)}")
    print(f"Message : {message}")


def show_next(capsules):
    today = get_today()
    capsule, ties = next_to_unlock(capsules, today)
    if capsule is None:
        print("No locked capsules.")
        return
    left = capsule.days_remaining(today)
    print(f"Next to unlock: '{capsule.title}' on {format_date(capsule.unlock_date)} "
          f"({plural_days(left)} left).")
    if ties:
        print(f"{ties} other capsule(s) unlock on the same date.")


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "capsules.json"
    override = testing_date()
    if override:
        print(f"[Testing mode: today is treated as {format_date(override)}]")
    capsules = []
    try:
        capsules, notes = storage.load_capsules(path)
        print(f"Loaded {len(capsules)} capsule(s) from {path}.")
        for note in notes:
            print(note)
    except FileNotFoundError:
        print(f"No saved capsules found ({path}). Starting fresh.")
    except (ValueError, OSError) as err:
        print(f"Could not read {path}: {err} Starting fresh.")

    try:
        while True:
            print(MENU)
            choice = input("Enter your choice:\n>> ").strip()
            if choice == "1":
                create_capsule(capsules, path)
            elif choice == "2":
                view_all(capsules)
            elif choice == "3":
                open_capsule(capsules)
            elif choice == "4":
                show_next(capsules)
            elif choice == "5":
                if save(capsules, path):
                    print("Capsules saved. Goodbye!")
                    break
            else:
                print("Invalid choice. Please enter a number from 1 to 5.")
    except (EOFError, KeyboardInterrupt):
        print()
        save(capsules, path)


if __name__ == "__main__":
    main()
