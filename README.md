# Habit Tracker for OOFPP 

A command-line habit tracker in Python for creating habits, checking them off and seeing your streaks.

## Features

- Create daily, weekly and monthly habits with a name and description
- Check off habits for today, or up to 7 days back
- See the current streak, the longest streak and the completion rate of each habit
- See which habit you struggled with most last month (all tied habits are shown)
- Undo the last check-off of a habit
- Damaged save files are kept as a timestamped backup, and you choose how to continue
- Five example habits with four weeks of data are offered on the first start

## Requirements

- Python 3.10 or newer
- The packages in `requirements.txt` (click, colorama, pytest)

## Installation

```
git clone https://github.com/zeynepseyitoglu/habit-tracker.git
cd habit-tracker
python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows PowerShell
source .venv/bin/activate         # macOS / Linux
pip install -r requirements.txt
```

## Usage

```
python cli.py
```

The app shows a numbered menu: type the number of an option and press Enter. Invalid answers are asked again. On the first start, the app offers five example habits with four weeks of data, so the analytics can be tried right away. Habits are saved to `habits.json` after every change.

## Running the tests

```
pytest
```

43 tests cover the Habit class, storage, the habit manager, the analytics, the example data and the menu.

## Project structure

| File | Responsibility |
|---|---|
| `habit.py` | Habit class and Periodicity enum; check-offs and undo |
| `habit_manager.py` | Holds all habits; add, find and delete; refuses duplicate names |
| `storage.py` | Saves and loads habits as JSON; backs up damaged files |
| `analytics.py` | Pure functions: streaks, completion rate, struggled most last month |
| `cli.py` | The interactive click menu |
| `seed_data.py` | Five example habits with four weeks of data |
| `tests/` | pytest tests and the shared fixture in `conftest.py` |

## Design

The data is modelled with object-oriented programming (`Habit`, `HabitManager`), while the analytics are pure functions in a functional style. Each file has one job. `HabitManager` is handed its habits instead of loading them, so it can be tested without files, and switching from JSON to a database such as SQLite would only change `storage.py`.