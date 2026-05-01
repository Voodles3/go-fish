import pytest

from src.command import (
    COMMANDS,
    Command,
    ConfirmationPolicy,
    default_allowed_states,
    handle_ask,
    handle_draw,
    handle_exit,
    handle_give,
    handle_help,
    handle_remove,
    handle_restart,
    handle_see,
    handle_sort,
    handle_status,
)
from src.engine import GameEngine, GameState


def test_command_defaults_acceptance_and_usage(engine: GameEngine) -> None:
    command = Command("demo", lambda engine, args: None, min_args=1, max_args=2)

    assert command.usage == "demo"
    assert command.allowed_states == set(GameState)
    assert not command.accepts_arg_count(0)
    assert command.accepts_arg_count(1)
    assert command.accepts_arg_count(2)
    assert not command.accepts_arg_count(3)
    assert not command.requires_confirmation(engine)


def test_confirmation_policy_respects_engine_state(engine: GameEngine) -> None:
    always = Command(
        "always",
        lambda engine, args: None,
        confirmation=ConfirmationPolicy.ALWAYS,
    )
    active_only = Command(
        "active",
        lambda engine, args: None,
        confirmation=ConfirmationPolicy.GAME_ACTIVE,
    )

    assert always.requires_confirmation(engine)
    assert not active_only.requires_confirmation(engine)

    engine.game_state = GameState.PLAYER_TURN

    assert active_only.requires_confirmation(engine)


def test_default_allowed_states_returns_all_states() -> None:
    assert default_allowed_states() == set(GameState)
    assert default_allowed_states() is not default_allowed_states()


def test_command_registry_contains_expected_public_commands() -> None:
    assert set(COMMANDS) == {
        "new",
        "exit",
        "restart",
        "help",
        "ask",
        "status",
        "sort",
        "see",
        "draw",
        "give",
        "remove",
    }
    assert COMMANDS["ask"].allowed_states == {GameState.PLAYER_TURN}
    assert COMMANDS["ask"].usage == "ask <rank>"
    assert COMMANDS["see"].dev
    assert COMMANDS["draw"].dev


def test_handle_help_prints_general_specific_and_unknown_help(
    engine: GameEngine, capsys: pytest.CaptureFixture[str]
) -> None:
    handle_help(engine, [])
    assert "Here are the commands" in capsys.readouterr().out

    handle_help(engine, ["ask"])
    output = capsys.readouterr().out
    assert "Name: ask" in output
    assert "Usage: ask <rank>" in output

    handle_help(engine, ["bogus"])
    assert "Unknown command: 'bogus'" in capsys.readouterr().out


def test_handle_see_dispatches_to_dev_views(
    monkeypatch: pytest.MonkeyPatch,
    engine: GameEngine,
    capsys: pytest.CaptureFixture[str],
) -> None:
    calls: list[str] = []
    monkeypatch.setattr(engine, "see_computer_hand", lambda: calls.append("hand"))
    monkeypatch.setattr(engine, "see_deck", lambda: calls.append("deck"))

    handle_see(engine, ["hand"])
    handle_see(engine, ["deck"])
    handle_see(engine, ["cards"])

    assert calls == ["hand", "deck"]
    assert "Correct usage: see <hand | deck>" in capsys.readouterr().out


def test_simple_command_handlers_dispatch_to_engine(
    monkeypatch: pytest.MonkeyPatch, engine: GameEngine
) -> None:
    calls: list[str] = []
    monkeypatch.setattr(engine, "restart", lambda: calls.append("restart"))
    monkeypatch.setattr(engine, "player_ask_for_card", lambda rank: calls.append(rank))
    monkeypatch.setattr(engine, "display_status", lambda: calls.append("status"))
    monkeypatch.setattr(engine, "sort_hand", lambda: calls.append("sort"))

    handle_restart(engine, [])
    handle_ask(engine, ["A"])
    handle_status(engine, [])
    handle_sort(engine, [])

    assert calls == ["restart", "A", "status", "sort"]


def test_handle_draw_draws_into_player_hand(
    monkeypatch: pytest.MonkeyPatch, engine: GameEngine
) -> None:
    calls: list[object] = []
    monkeypatch.setattr(engine, "draw_card", lambda hand: calls.append(hand))

    handle_draw(engine, [])

    assert calls == [engine.player_hand]


def test_handle_give_dispatches_to_requested_hand_or_player_default(
    monkeypatch: pytest.MonkeyPatch, engine: GameEngine
) -> None:
    calls: list[tuple[object, str]] = []
    monkeypatch.setattr(
        engine,
        "give_card_from_deck",
        lambda hand, rank: calls.append((hand, rank)),
    )

    handle_give(engine, ["player", "A"])
    handle_give(engine, ["computer", "K"])
    handle_give(engine, ["Q"])

    assert calls == [
        (engine.player_hand, "A"),
        (engine.computer_hand, "K"),
        (engine.player_hand, "Q"),
    ]


def test_handle_remove_dispatches_to_requested_hand_or_player_default(
    monkeypatch: pytest.MonkeyPatch, engine: GameEngine
) -> None:
    calls: list[tuple[object, str]] = []
    monkeypatch.setattr(
        engine,
        "remove_card_from_hand",
        lambda hand, rank: calls.append((hand, rank)),
    )

    handle_remove(engine, ["player", "A"])
    handle_remove(engine, ["computer", "K"])
    handle_remove(engine, ["Q"])

    assert calls == [
        (engine.player_hand, "A"),
        (engine.computer_hand, "K"),
        (engine.player_hand, "Q"),
    ]


def test_handle_exit_exits_process(
    monkeypatch: pytest.MonkeyPatch, engine: GameEngine
) -> None:
    exit_codes: list[int] = []

    def fake_exit(code: int = 0) -> None:
        exit_codes.append(code)
        raise SystemExit(code)

    monkeypatch.setattr("sys.exit", fake_exit)

    with pytest.raises(SystemExit):
        handle_exit(engine, [])

    assert exit_codes == [0]
