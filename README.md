# Time Capsule - Letters to Your Future Self

A menu-driven Python program that stores messages as digital time capsules. Each capsule stays
locked until a date chosen by its author. Capsules are saved to a file, so the lock survives a restart.

## Run
```bash
python main.py                  # uses capsules.json
python main.py other.json       # use a different file
python test_capsules.py         # run the tests
```
Standard library only (no installation needed).

## Files
| File | Purpose |
|---|---|
| `main.py` | Menu loop, prompts, input validation |
| `capsule.py` | `Capsule` class (title, message, unlock date), date helpers, search functions |
| `storage.py` | File handling: saves and loads capsules (each capsule is a dictionary) |
| `test_capsules.py` | 21 checks for the lock, dates, persistence and errors |
| `capsules.json` | Saved capsules from a real run |
| `screenshots/` | Screenshots of the menu and outputs |

## How the lock works
- Each capsule's **unlock date is saved in the file** (as `YYYY-MM-DD`).
- Every time a capsule is opened, viewed or checked, the program asks for **today's date again** and compares it
  with the saved unlock date. A capsule is **Ready on or after** its unlock date. Nothing is cached between runs.
- The message is only returned by `Capsule.read_message(today)`, which raises `CapsuleLockedError` if the capsule
  is still locked. No menu option prints a locked message: *View all* and *Next to unlock* show only titles,
  dates, status and days remaining.
- Not accepted: an empty title, an empty message, a duplicate title (ignoring case), a wrong date format
  (only `DD-MM-YYYY`), a date that does not exist (e.g. `31-02-2027`), or a date in the past (today is allowed).

## Error handling
Missing file -> starts fresh. Damaged file -> a `.bak` copy is kept, then starts fresh. Invalid or duplicate records
in a file are skipped (with a `.bak` copy). Invalid menu choices, dates, titles and messages ask again.
Save errors are reported without crashing.

## Testing with a different "today"
To test the restart scenario without waiting for real days, set the environment variable `TIMECAPSULE_TODAY`:
```bash
# Linux / macOS / Codespaces
TIMECAPSULE_TODAY=10-12-2026 python main.py
# Windows PowerShell
$env:TIMECAPSULE_TODAY="10-12-2026"; python main.py
```
The program prints `[Testing mode: today is treated as ...]` when this is used. **The screenshots were taken
this way**: day 1 = 01-12-2026, then restarts on 10-12-2026 and 15-01-2027, matching the sample in the brief.
Without the variable, the real system date is used.

## Screenshots
**Creating capsules, including empty title/message, wrong date formats, non-existent date, past date and duplicate title**
![](screenshots/01_create_capsules.png)

**View all, open (locked / ready / not found), next to unlock, invalid choice**
![](screenshots/02_view_open_next.png)

**After restarting on 10-12-2026: still locked, 36 days left (it was 45 on 01-12-2026)**
![](screenshots/03_restart_still_locked.png)

**On 15-01-2027 the same capsule opens and shows its message**
![](screenshots/04_unlocked_on_date.png)

**Missing file and empty list**
![](screenshots/05_missing_file.png)

**Damaged file**
![](screenshots/06_damaged_file.png)

**Tests**
![](screenshots/07_tests.png)

## Limitation
The lock works only inside the program. Anyone who opens `capsules.json` can read the messages, and
anyone can change the computer's clock, so **do not store private information**.
