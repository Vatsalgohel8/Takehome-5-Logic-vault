"""Tests: python test_capsules.py"""
import json
import os
import tempfile
from datetime import date

import storage
from capsule import (Capsule, CapsuleLockedError, find_capsule, get_today,
                     next_to_unlock, parse_date)

D = date
rows = []


def check(name, condition):
    rows.append((name, "PASS" if condition else "FAIL"))
    assert condition, name


# ---- status and days remaining (today = 01-12-2026, as in the sample) ----
today = D(2026, 12, 1)
c = Capsule("My 4th Semester Goal", "Build one project on my own.", D(2027, 1, 15), today)
check("locked, 45 days remaining on 01-12-2026", (c.status(today), c.days_remaining(today)) == ("Locked", 45))
check("locked, 36 days remaining on 10-12-2026", c.days_remaining(D(2026, 12, 10)) == 36)
check("still Locked the day before (14-01-2027)", c.status(D(2027, 1, 14)) == "Locked")
check("Ready on the unlock date (15-01-2027)", c.status(D(2027, 1, 15)) == "Ready")
check("Ready after the unlock date", c.status(D(2030, 1, 1)) == "Ready")

# ---- the lock really blocks the message ----
try:
    c.read_message(today)
    check("read_message refuses while locked", False)
except CapsuleLockedError as err:
    check("read_message refuses while locked (days=45)", err.days == 45)
check("message returned when ready", c.read_message(D(2027, 1, 15)) == "Build one project on my own.")
check("repr never contains the message", "Build one project" not in repr(c) and "Build one project" not in str(c))

# ---- date validation ----
for bad in ["2027/01/15", "15-1-2027", "31-02-2027", "15-13-2027", "abc", "", "15-01-27"]:
    try:
        parse_date(bad)
        check(f"rejects date '{bad}'", False)
    except ValueError:
        pass
check("rejects 7 wrong date formats", True)
check("accepts 15-01-2027", parse_date("15-01-2027") == D(2027, 1, 15))

# ---- empty values ----
for t, m in [("", "x"), ("   ", "x"), ("t", ""), ("t", "  ")]:
    try:
        Capsule(t, m, D(2027, 1, 1))
        check("rejects empty title/message", False)
    except ValueError:
        pass
check("rejects empty title and empty message", True)

# ---- persistence: the lock survives a restart ----
with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "caps.json")
    original = [c, Capsule("Note", "Hi", D(2026, 12, 1), today)]
    storage.save_capsules(path, original)
    loaded, notes = storage.load_capsules(path)          # "restart"
    check("2 capsules reloaded, no notes", len(loaded) == 2 and notes == [])
    first = find_capsule(loaded, "my 4th semester goal")
    check("title search ignores case", first is not None)
    check("still locked after restart, 36 days on 10-12-2026",
          (first.status(D(2026, 12, 10)), first.days_remaining(D(2026, 12, 10))) == ("Locked", 36))
    check("unlock date stored in the file", json.load(open(path))["capsules"][0]["unlock_date"] == "2027-01-15")

    # next to unlock
    cap, ties = next_to_unlock(loaded, D(2026, 12, 10))
    check("next to unlock skips Ready capsules", cap.title == "My 4th Semester Goal" and ties == 0)
    check("no locked capsules -> None", next_to_unlock(loaded, D(2030, 1, 1)) == (None, 0))

    # missing file
    try:
        storage.load_capsules(os.path.join(d, "missing.json"))
        check("missing file raises FileNotFoundError", False)
    except FileNotFoundError:
        check("missing file raises FileNotFoundError", True)

    # damaged file keeps a backup
    bad = os.path.join(d, "bad.json")
    open(bad, "w").write("{not json")
    try:
        storage.load_capsules(bad)
        check("damaged file raises ValueError", False)
    except ValueError:
        check("damaged file raises ValueError and keeps .bak", os.path.exists(bad + ".bak"))

    # invalid / duplicate records are skipped, not crashes
    mixed = os.path.join(d, "mixed.json")
    good = c.to_dict()
    json.dump({"capsules": [good, good, {"title": "x"}]}, open(mixed, "w"))
    loaded, notes = storage.load_capsules(mixed)
    check("duplicate and invalid records skipped", len(loaded) == 1 and len(notes) == 3)

check("get_today() returns a date", isinstance(get_today(), date))

width = max(len(n) for n, _ in rows)
for name, result in rows:
    print(f"{name:<{width}}  {result}")
print(f"\n{len(rows)} checks - all passed.")
