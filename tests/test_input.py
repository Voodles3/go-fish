from types import SimpleNamespace
from typing import cast

import pytest

from src import input as input_module
from src.config import GameConfig
from src.engine import GameEngine, GameState
from src.input import UserCommand, get_confirmation, parse_command

ORIGINAL_HANDLE_USER_INPUT = input_module.handle_user_input


def test_parse_command_normalizes_whitespace_and_case() -> None:
    assert parse_command("  ASK   A  ") == UserCommand("ask", ["a"])
    assert parse_command("status") == UserCommand("status", [])
    assert parse_command("   ") == UserCommand("", [])


@pytest.mark.parametrize(
    ("answer", "expected"),
    [
        ("y", True),
        ("n", False),
        ("maybe", False),
    ],
)
def test_get_confirmation(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    answer: str,
    expected: bool,
) -> None:
    monkeypatch.setattr("builtins.input", lambda prompt: answer)

    assert get_confirmation() is expected
    output = capsys.readouterr().out
    if answer not in ["y", "n"]:
        assert "Operation canceled" in output
    else:
        assert output == ""


class FakeEngine(SimpleNamespace):
    def __init__(
        self,
        *,
        game_state: GameState = GameState.INACTIVE,
        dev_mode: bool = True,
    ) -> None:
        super().__init__()
        self.game_state = game_state
        self.config = GameConfig(dev_mode=dev_mode)
        self.display = SimpleNamespace(display_status_msg=self.display_status)
        self.calls: list[str] = []

    def start_game(self) -> None:
        self.calls.append("start_game")

    def display_status(self, engine: GameEngine) -> None:
        assert engine is self
        self.calls.append("display_status")

    def see_deck(self) -> None:
        self.calls.append("see_deck")


def run_one_input(
    monkeypatch: pytest.MonkeyPatch, engine: FakeEngine, *answers: str
) -> None:
    responses = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt: next(responses))
    monkeypatch.setattr(input_module, "handle_user_input", lambda engine: None)
    ORIGINAL_HANDLE_USER_INPUT(cast(GameEngine, engine))


def test_handle_user_input_dispatches_valid_command(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    engine = FakeEngine(game_state=GameState.PLAYER_TURN)

    run_one_input(monkeypatch, engine, "status")

    assert engine.calls == ["display_status"]


def test_handle_user_input_rejects_unknown_and_dev_commands_when_hidden(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    run_one_input(monkeypatch, FakeEngine(), "nope")
    assert "Unknown command: 'nope'" in capsys.readouterr().out

    run_one_input(
        monkeypatch,
        FakeEngine(game_state=GameState.PLAYER_TURN, dev_mode=False),
        "see deck",
    )
    assert "Unknown command: 'see'" in capsys.readouterr().out


def test_handle_user_input_rejects_unavailable_and_invalid_arg_commands(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    run_one_input(monkeypatch, FakeEngine(), "status")
    assert "Unavailable command: 'status'" in capsys.readouterr().out

    run_one_input(
        monkeypatch, FakeEngine(game_state=GameState.PLAYER_TURN), "status now"
    )
    assert "Correct usage: status" in capsys.readouterr().out


def test_handle_user_input_honors_confirmation(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    engine = FakeEngine(game_state=GameState.PLAYER_TURN)

    run_one_input(monkeypatch, engine, "new", "n")

    assert engine.calls == []
    assert capsys.readouterr().out == ""

    run_one_input(monkeypatch, engine, "new", "y")

    assert engine.calls == ["start_game"]


def test_handle_user_input_ignores_blank_input(monkeypatch: pytest.MonkeyPatch) -> None:
    engine = FakeEngine()

    run_one_input(monkeypatch, engine, "")

    assert engine.calls == []
