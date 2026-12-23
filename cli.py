"""Interactive menu for the habit tracker."""

import colorama
import click

from datetime import datetime, timedelta
from habit import Habit, Periodicity
from habit_manager import HabitManager
from seed_data import create_predefined_habits
from analytics import habits_by_periodicity, current_streak_for, struggled_most_last_month, missed_periods_last_month, longest_streak_overall, longest_streak_for
from storage import load_habits, save_habits, backup_damaged_file

HABITS_FILE = 'habits.json'


def _add_habit_from_menu(manager: HabitManager) -> None:
    """Ask for a new habit's details, add it and save."""
    name = click.prompt("Name").strip()
    description = click.prompt('Description').strip()
    periodicity = click.prompt(
        "Periodicity",
        type=click.Choice(["daily", "weekly", "monthly"], case_sensitive=False),
        default="daily",
    )
    habit = Habit(name, description, Periodicity(periodicity.lower()))
    try:
        manager.add_habit(habit)
    except ValueError as error:
        click.secho(str(error), fg="red")
        return
    save_habits(manager.get_all(), HABITS_FILE)
    click.echo(f'Added "{name}" ({periodicity}).')


def _choose_habit(manager: HabitManager, question: str) -> Habit | None:
    """Show the habits as a numbered list and return the one the user picks.
    
    Returns None if there are no habits.
    """
    habits = manager.get_all()
    if not habits:
        click.echo("You have no habits yet.")
        return None
    click.echo(question)
    for number, habit in enumerate(habits, start=1):
        click.echo(f" {number}) {habit.name}")
    choice = click.prompt("Choose", type=click.IntRange(1, len(habits)))
    return habits[choice - 1]


def _check_off_from_menu(manager: HabitManager) -> None:
    """Let user pick a habit and check it off, today or a recent day.
    """
    habit = _choose_habit(manager, "Which habit did you do?")
    if habit is None:
        return
    days_ago = click.prompt(
        "How many days ago? (0 = today)", type=click.IntRange(0, 7), default=0
    )
    try:
        habit.check_off(datetime.now() - timedelta(days=days_ago))
    except ValueError as error:
        click.secho(str(error), fg="red")
        return
    save_habits(manager.get_all(), HABITS_FILE)
    click.secho(f'Checked off "{habit.name}". Nice work!', fg="green")


def _show_habits_from_menu(manager: HabitManager) -> None:
    """List the habits, either all of them or only one."""
    which = click.prompt(
        "Show which habits?",
        type=click.Choice(['all', 'daily', 'weekly', 'monthly'], case_sensitive=False),
        default='all'
    )
    habits = manager.get_all()
    if which.lower() != "all":
        habits = habits_by_periodicity(habits, Periodicity(which.lower()))
    if not habits:
        click.echo("No habits to show.")
        return
    for habit in habits:
        click.echo(f' - {habit.name} ({habit.periodicity.value}): {habit.description}')


def _show_streaks_from_menu(manager: HabitManager) -> None:
    """Show each habit's current and longest streak, and last month's weakest habits."""
    habits = manager.get_all()
    if not habits:
        click.echo("You have no habits yet.")
        return
    today = datetime.now()
    for habit in habits:
        click.echo(
            f" - {habit.name} ({habit.periodicity.value}): "
            f"current streak {current_streak_for(habit, today)}, "
            f"longest {longest_streak_for(habit)}"
        )
    click.echo(f"Best streak overall among all habits: {longest_streak_overall(habits)}.")

    click.echo("")
    struggled = struggled_most_last_month(habits, today)
    if not struggled:
        click.echo("Last month you didn't miss anything. Good job!")
    else:
        missed = missed_periods_last_month(struggled[0], today)
        names = ", ".join(h.name for h in struggled)
        click.secho(f"Struggled most last month: {names} ({missed} missed)", fg="yellow")

def _delete_habit_from_menu(manager: HabitManager) -> None:
    """Let the user pick a habit and delete it after confirming."""
    habit = _choose_habit(manager, "Which habit should be deleted?")
    if habit is None:
        return
    if click.confirm(f'Delete "{habit.name}" and all its history?'):
        manager.delete_habit(habit.name)
        save_habits(manager.get_all(), HABITS_FILE)
        click.echo(f'Deleted "{habit.name}".')
    else:
        click.echo("Nothing deleted.")


def _undo_last_check_off_from_menu(manager: HabitManager) -> None:
    """Let the user pick a habit and remove its most recent check-off."""
    habit = _choose_habit(manager, "Which habit's last check-off should be undone?")
    if habit is None:
        return
    if not habit.completions:
        click.echo(f'"{habit.name}" has no check-offs to undo.')
        return
    last = habit.completions[-1]
    if not click.confirm(f"Remove the check-off from {last:%Y-%m-%d %H:%M}?"):
        return
    habit.undo_last_check_off()
    save_habits(manager.get_all(), HABITS_FILE)
    click.echo(f'Removed the last check-off of "{habit.name}".')


@click.command()
def main():
    """Start the main habit tracker menu."""
    colorama.just_fix_windows_console()
    try:
        habits = load_habits(HABITS_FILE)
    except ValueError as e:
        click.secho(str(e), fg="red")
        if click.confirm("Set the damaged file aside and start fresh?"):
            backup = backup_damaged_file(HABITS_FILE)
            click.echo(f"The old file is now kept as {backup}")
            habits = []
        else:
            click.secho("Please fix or delete the habits.json file manually, and restart the app.", fg="yellow")
            return
    
    if not habits and click.confirm("No habits yet. Load 5 example habits with 4 weeks of data?"):
        habits = create_predefined_habits()
        save_habits(habits, HABITS_FILE)

    manager = HabitManager(habits)
    click.secho("\nWelcome to Habit Tracker!", fg='magenta', bold=True)

    while True:
        click.secho("\nWhat would you like to do?\n", fg="cyan", bold=True)
        click.echo("  1) Add a habit")
        click.echo("  2) Check off a habit")
        click.echo("  3) See my habits")
        click.echo("  4) See my streaks")
        click.echo("  5) Delete a habit")
        click.echo("  6) Undo Last check-off action")
        click.echo("  7) Quit")
        choice = click.prompt("\nChoose", type=click.IntRange(1, 7))

        if choice == 1:
            _add_habit_from_menu(manager)
            click.echo('\n')
        elif choice == 2:
            _check_off_from_menu(manager)
            click.echo('\n')
        elif choice == 3:
            _show_habits_from_menu(manager)
            click.echo('\n')
        elif choice == 4:
            _show_streaks_from_menu(manager)
            click.echo('\n')
        elif choice == 5:
            _delete_habit_from_menu(manager)
            click.echo('\n')
        elif choice == 6:
            _undo_last_check_off_from_menu(manager)
            click.echo('\n')
        elif choice == 7:
            click.echo("Goodbye! Your habits are saved.")
            click.echo('\n')
            break


if __name__ == "__main__":
    main()