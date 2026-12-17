"""Test for persistence of habits."""

import pytest

from pathlib import Path
from habit import Habit, Periodicity
from storage import load_habits, save_habits, backup_damaged_file


def test_save_then_load_keeps_habit(tmp_path):
    path = tmp_path/"habits.json"
    water = Habit('Water', 'Drink 2 Liters', Periodicity.DAILY)
    water.check_off()

    save_habits([water], path)
    loaded = load_habits(path)

    assert loaded[0].name == "Water"
    assert loaded[0].periodicity == Periodicity.DAILY
    assert loaded[0].completions == water.completions

def test_load_missing_file_gives_empty_list(tmp_path):
    path = tmp_path / "habits.json"
    loaded = load_habits(path)

    assert loaded == []

def test_loading_damaged_file_raises_error(tmp_path):
    path = tmp_path / "habits.json"
    path.write_text("{I am a broken JSON file")

    with pytest.raises(ValueError):
        load_habits(str(path))

def test_backing_up_stores_damaged_file(tmp_path):
    path = tmp_path / "habits.json"
    path.write_text("{I am a broken JSON file")

    backup = backup_damaged_file(str(path))

    assert not path.exists()
    assert Path(backup).exists()