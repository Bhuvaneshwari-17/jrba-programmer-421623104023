# JRBA Programmer - Vaigai Parcel Service

Python tools for Vaigai Parcel Service (VPS), a courier company in Tiruchirappalli:
parcel classes, a shortest-route finder, a bookings checker and a monthly billing module.
Only the Python standard library and pytest are used.

## How to run

```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python vps.py summary data/bookings.csv
python -m pytest
```

Run every command from the top folder of the repository.

## Commands of vps.py

| Command | What it does | Exit codes |
|---|---|---|
| `python vps.py summary <bookings.csv>` | Prints valid count, rejected count, total charge and count by service | 0 = ok, 1 = file not found |
| `python vps.py export <bookings.csv> <output.json>` | Writes valid parcels, rejected rows and total charge to a JSON file (creates the folder) | 0 = ok, 1 = file not found |
| `python vps.py route <from> <to> [--roads <file>]` | Prints the shortest route and km, or "No route" if none | 0 = ok or no route, 1 = unknown town or file not found |

## Files

- `algorithms.py`, `COMPLEXITY.md`, `bench.py` - searching, sorting, routes and Big-O
- `models.py` - Parcel classes and Hub
- `billing.py`, `BUGS.md` - monthly billing and the 6 bugs fixed
- `tests/test_vps.py` - automated tests (run by GitHub Actions)
