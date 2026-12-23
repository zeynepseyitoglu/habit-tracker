"""Tests for Habit class."""

from datetime import datetime, timedelta
import pytest

from habit import Habit, Periodicity


def test_new_habit_no_completions():
    water = Habit('Water', 'Drink 2 Liters', Periodicity.DAILY)
    assert water.completions == []


def test_check_off_adds_log():
    cook = Habit('Cook a meal', 'Cook a homemade meal', Periodicity.WEEKLY)
    cook.check_off()

    assert len(cook.completions) == 1


def test_check_off_accepts_a_past_date():
    past = datetime(2026, 10, 1, 9, 0)
    clean = Habit('Clean', 'Tidy a little each night', Periodicity.DAILY, created_at=datetime(2020, 1, 1))

    clean.check_off(past)

    assert clean.completions == [past]


def test_repr_gives_correct_string():
    h = Habit("Drink water", "8 Glasses", Periodicity.DAILY)
    assert repr(h) == "Habit('Drink water', Periodicity.DAILY)"


def test_future_dates_are_refused():
    h = Habit("Drink water", "8 Glasses", Periodicity.DAILY)
    with pytest.raises(ValueError):
        h.check_off(datetime.now() + timedelta(days=1))


def test_check_off_before_creation_refused():
    h = Habit("Make bubbles", "Have some fun idk", Periodicity.DAILY, created_at=datetime(2026, 1, 10))
    with pytest.raises(ValueError):
        h.check_off(datetime(2026, 1, 5))


def test_undo_removes_the_last_check_off():
    h = Habit("Read", "10 pages", Periodicity.DAILY, created_at=datetime(2026, 1, 1))
    h.check_off(datetime(2026, 1, 5))
    h.check_off(datetime(2026, 1, 6))
    assert h.undo_last_check_off() is True
    assert h.completions == [datetime(2026, 1, 5)]


def test_undo_with_no_check_offs_returns_false():
    h = Habit("Read", "10 pages", Periodicity.DAILY)
    assert h.undo_last_check_off() is False