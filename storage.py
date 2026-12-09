"""File handling: save and load capsules as JSON (each capsule is a dictionary)."""
import json
import os
import shutil

from capsule import Capsule, find_capsule


def save_capsules(path, capsules):
    """Write all capsules to the file. Writes a temp file first so a crash cannot corrupt the data."""
    data = {"capsules": [c.to_dict() for c in capsules]}
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def load_capsules(path):
    """Return (list_of_capsules, notes).

    Raises FileNotFoundError if the file does not exist.
    Raises ValueError if the file is unreadable (a .bak copy is kept first).
    """
    with open(path, "r", encoding="utf-8") as f:       # FileNotFoundError passes up
        try:
            data = json.load(f)
            records = data["capsules"]
            if not isinstance(records, list):
                raise TypeError
        except (json.JSONDecodeError, KeyError, TypeError):
            f.close()
            shutil.copy2(path, path + ".bak")
            raise ValueError(f"The file is damaged. A copy was kept as {path}.bak.")
    capsules, notes = [], []
    for record in records:
        try:
            capsule = Capsule.from_dict(record)
        except ValueError:
            notes.append("Skipped one invalid record.")
            continue
        if find_capsule(capsules, capsule.title):
            notes.append(f"Skipped duplicate title '{capsule.title}'.")
            continue
        capsules.append(capsule)
    if notes:
        shutil.copy2(path, path + ".bak")
        notes.append(f"The original file was kept as {path}.bak")
    return capsules, notes
