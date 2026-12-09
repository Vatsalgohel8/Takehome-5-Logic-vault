"""Capsule class and date helpers."""
import os
import re
from datetime import date, datetime

DATE_FORMAT = "%d-%m-%Y"
_DATE_PATTERN = re.compile(r"^\d{2}-\d{2}-\d{4}$")


class CapsuleLockedError(Exception):
    """Raised when someone tries to read a message before its unlock date."""

    def __init__(self, days):
        super().__init__(f"locked for {days} more day(s)")
        self.days = days


def parse_date(text):
    """Parse DD-MM-YYYY strictly. Raises ValueError with a friendly message."""
    text = text.strip()
    if not _DATE_PATTERN.match(text):
        raise ValueError("Wrong format. Use DD-MM-YYYY, for example 15-01-2027.")
    try:
        return datetime.strptime(text, DATE_FORMAT).date()
    except ValueError:
        raise ValueError("That date does not exist. Use DD-MM-YYYY, for example 15-01-2027.")


def format_date(d):
    return d.strftime(DATE_FORMAT)


def testing_date():
    """Return the date set in TIMECAPSULE_TODAY (a testing aid), or None."""
    override = os.environ.get("TIMECAPSULE_TODAY", "").strip()
    if not override:
        return None
    try:
        return parse_date(override)
    except ValueError:
        return None


def get_today():
    """Today's date. Called every time a capsule is checked, never cached."""
    return testing_date() or date.today()


def plural_days(n):
    return f"{n} day" + ("" if n == 1 else "s")


class Capsule:
    def __init__(self, title, message, unlock_date, created_on=None):
        title, message = title.strip(), message.strip()
        if not title:
            raise ValueError("Title cannot be empty.")
        if not message:
            raise ValueError("Message cannot be empty.")
        self.title = title
        self._message = message            # only readable through read_message()
        self.unlock_date = unlock_date     # datetime.date
        self.created_on = created_on or get_today()

    # ---- lock logic: always compares with the date passed in (today) ----
    def is_ready(self, today):
        return today >= self.unlock_date

    def status(self, today):
        return "Ready" if self.is_ready(today) else "Locked"

    def days_remaining(self, today):
        return max(0, (self.unlock_date - today).days)

    def read_message(self, today):
        if not self.is_ready(today):
            raise CapsuleLockedError(self.days_remaining(today))
        return self._message

    # ---- saving / loading as a dictionary ----
    def to_dict(self):
        return {"title": self.title,
                "message": self._message,
                "unlock_date": self.unlock_date.isoformat(),
                "created_on": self.created_on.isoformat()}

    @classmethod
    def from_dict(cls, data):
        """Build a Capsule from a saved dict. Raises ValueError if it is invalid."""
        try:
            return cls(str(data["title"]), str(data["message"]),
                       date.fromisoformat(data["unlock_date"]),
                       date.fromisoformat(data["created_on"]))
        except (KeyError, TypeError) as err:
            raise ValueError(f"bad capsule record: {err!r}")

    def __repr__(self):                    # never includes the message
        return f"Capsule({self.title!r}, unlocks {format_date(self.unlock_date)})"


def find_capsule(capsules, title):
    """Loop through the list and return the capsule with this title (ignoring case), or None."""
    wanted = title.strip().casefold()
    for capsule in capsules:
        if capsule.title.casefold() == wanted:
            return capsule
    return None


def next_to_unlock(capsules, today):
    """Return (capsule, number_of_others_on_same_day) for the earliest locked capsule, or (None, 0)."""
    best, ties = None, 0
    for capsule in capsules:
        if capsule.is_ready(today):
            continue
        if best is None or capsule.unlock_date < best.unlock_date:
            best, ties = capsule, 0
        elif capsule.unlock_date == best.unlock_date:
            ties += 1
    return best, ties
