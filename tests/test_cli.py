from click.testing import CliRunner

from cli import main
from storage import load_habits


def test_menu_adds_a_habit_and_quits(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    runner = CliRunner()
    
    answers = "n\n1\nRead\n10 pages\ndaily\n7\n"
    result = runner.invoke(main, input=answers)
    assert result.exit_code == 0
    habits = load_habits("habits.json")
    assert [h.name for h in habits] == ["Read"]