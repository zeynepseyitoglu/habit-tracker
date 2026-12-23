"""Pure function for analysing habits.

Every function receives habits as input and returns a result.
"""
from datetime import datetime, timedelta

from habit import Habit, Periodicity


def tracked_habit_names(habits: list[Habit]) -> list[str]:
    """Return the names of all currently tracked habits.

    Args:
        habits: The habits to list.

    Returns:
        The habit names, in the same order as the habits.
    """   
    return [h.name for h in habits]


def habits_by_periodicity(habits: list[Habit], periodicity: Periodicity) -> list[Habit]:
    """Return only the habits with the given periodicity.

    Args:
        habits: The habits to filter.
        periodicity: The periodicity to keep, e.g. Periodicity.WEEKLY.

    Returns:
        A new list containing the matching habits, in their original order.
    """
    return [h for h in habits if h.periodicity == periodicity]


def period_number(when: datetime, periodicity: Periodicity) -> int:
    """Return a number identifying the period (the "box") a check-off falls in.

    Consecutive periods always have consecutive numbers, even across
    months and years, so a streak is a run of numbers that differ by 1.

    Args:
        when: When the habit was checked off.
        periodicity: How often the habit repeats.

    Returns:
        A whole number for the day, week or month of ``when``.
    """
    if periodicity == Periodicity.DAILY:
        return when.date().toordinal()
    if periodicity == Periodicity.WEEKLY:
        return (when.date().toordinal() - when.weekday()) // 7
    return when.year * 12 + when.month

def completed_periods(habit: Habit) -> list[int]:
    """Return the numbers of every period in which the habit was 
    compelted.
    
    Args: 
        habit: The habit to examine.
        
    Returns:
        sorted period numbers without duplicates.
    """
    return sorted(
        {period_number(t, habit.periodicity) for t in habit.completions}
    )

def longest_streak_for(habit: Habit) -> int:
    """Return the longest run of consecutive completed periods.

    Args:
        habit: The habit to examine.

    Returns:
        The length of the longest streak, or 0 if the habit
        was never completed.
    """
    periods = completed_periods(habit)
    if not periods:
        return 0

    current = 1
    best = 1
    previous = periods[0]

    for period in periods[1:]:
        if period == previous + 1:
            current = current + 1
        else:
            current = 1
        if current > best:
            best = current
        previous = period
    return best


def longest_streak_overall(habits: list[Habit]) -> int:
    """Calculate the longest streak among all habits.
    
    Args:
        habits: The habit list to compare.
        
    Returns:
        The longest streak of all habits, or 0 if there are no habits.
    """
    return(
        max([longest_streak_for(h) for h in habits], default=0)
    )


def last_month_range(today: datetime) -> tuple[datetime, datetime]:
    """Find the first and last day of the month before ``today``.

    Args:
        today: The date to count back from.

    Returns:
        A tuple with the first and the last day of the previous month.
    """
    first_of_this_month = today.replace(day=1)              
    last_of_last_month = first_of_this_month - timedelta(days=1)
    first_of_last_month = last_of_last_month.replace(day=1)
    return first_of_last_month, last_of_last_month


def missed_periods_last_month(habit: Habit, today: datetime) -> int:
    """Count how many periods of last month the habit was not done.

    Periods before the habit was created are not counted as missed.

    Args:
        habit: The habit to check.
        today: The date to count back from.

    Returns:
        The number of missed periods in the previous month.
    """

    first, last = last_month_range(today)
    start = max(first, habit.created_at)
    p = habit.periodicity
    should_be_done = range(period_number(start, p), period_number(last, p) + 1)
    done = completed_periods(habit)
    return len([box for box in should_be_done if box not in done])


def struggled_most_last_month(habits: list[Habit], today: datetime) -> list[Habit]:
    """Find the habits with the most missed periods last month.

    If several habits share the highest number, all of them are returned.

    Args:
        habits: The habits to compare.
        today: The date to count back from.

    Returns:
        The habits with the most missed periods, or an empty list if
        nothing was missed (or there are no habits).
    """
    most = max([missed_periods_last_month(h, today) for h in habits], default=0)
    if most == 0:
        return []
    return [h for h in habits if missed_periods_last_month(h, today) == most]


def current_streak_for(habit:  Habit, today: datetime) -> int:
    """Count the habit's streak up to now.
    
    The current period doesn't break the streak if it is not chekced-off yet.
    
    Args:
        habit: The habit to check.
        today: The current date.
        
    Returns:
        The number of consecutive completed perpiods up to now.
    """
    #A way to figure out on which day of the current streak a user is. Today does not count.
    #Keeps counting backwards until it meets an empty box.

    done = completed_periods(habit)
    box = period_number(today, habit.periodicity)
    if box not in done:
        box = box - 1
    streak = 0 
    while box in done:
        streak = streak + 1
        box = box - 1
    return streak


def completion_rate(habit: Habit, today: datetime) -> float:
    """Share of periods sincethe habit was created that are completed.
    
    The current period only counts when it is done.
    
    Args: 
        habit: The habit to check.
        today: The current date.
        
    Returns:
        A number from 0.0 to 1.0.
    """
    p = habit.periodicity
    first = period_number(habit.created_at, p)
    last = period_number(today, p)
    done = completed_periods(habit)
    if last not in done:
        last = last - 1
    possible = last - first + 1
    if possible <= 0:
        return 0.0
    done_count = len([box for box in range(first, last + 1) if box in done])
    return done_count/possible
    