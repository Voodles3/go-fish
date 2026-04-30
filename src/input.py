from dataclasses import dataclass

from src.command import COMMANDS
from src.engine import GameEngine
from src.prompts import (
    CONFIRMATION_MSG,
    CURSOR,
    INVALID_ARGS_MSG,
    UNAVAILABLE_COMMAND_MSG,
    UNKNOWN_COMMAND_MSG,
)


@dataclass
class UserCommand:
    command: str
    args: list[str]


def parse_command(user_input: str) -> UserCommand:
    user_input = user_input.strip().lower()
    if not user_input:
        return UserCommand("", [])

    parts = user_input.split()
    command = parts[0]
    args = parts[1:] if len(parts) > 1 else []
    return UserCommand(command, args)


def get_confirmation() -> bool:
    user_input = input(CONFIRMATION_MSG).strip().lower()
    if user_input not in ["y", "n"]:
        print("Operation canceled\n")
        return False
    return user_input == "y"


def handle_user_input(engine: GameEngine) -> None:

    raw_input = input(CURSOR).strip().lower()
    if not raw_input:
        return handle_user_input(engine)

    parsed = parse_command(raw_input)

    command = COMMANDS.get(parsed.command)

    def _fail(msg: str) -> None:
        print(msg)
        handle_user_input(engine)

    if command is None or (command.dev and not engine.config.dev_mode):
        msg = UNKNOWN_COMMAND_MSG.format_map({"command": parsed.command})
        return _fail(msg)

    if engine.game_state not in command.allowed_states:
        msg = UNAVAILABLE_COMMAND_MSG.format_map({"command": command.name})
        return _fail(msg)

    if not command.accepts_arg_count(len(parsed.args)):
        msg = INVALID_ARGS_MSG.format_map({"usage": command.usage})
        return _fail(msg)

    if command.requires_confirmation(engine) and not get_confirmation():
        return handle_user_input(engine)

    command.handler(engine, parsed.args)
    handle_user_input(engine)
