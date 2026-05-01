import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum

from src.engine import GameEngine, GameState
from src.prompts import HELP_MSG, INVALID_ARGS_MSG, UNKNOWN_COMMAND_MSG, USAGE_MSG


class ConfirmationPolicy(Enum):
    NEVER = "never"
    GAME_ACTIVE = "game_active"
    ALWAYS = "always"


type CommandHandler = Callable[[GameEngine, list[str]], None]


def default_allowed_states() -> set[GameState]:
    return set(GameState)


@dataclass(frozen=True)
class Command:
    name: str
    handler: CommandHandler
    allowed_states: set[GameState] = field(default_factory=default_allowed_states)
    min_args: int = 0
    max_args: int = 0
    confirmation: ConfirmationPolicy = ConfirmationPolicy.NEVER
    description: str = ""
    usage: str | None = None
    dev: bool = False

    def accepts_arg_count(self, count: int) -> bool:
        return self.min_args <= count <= self.max_args

    def requires_confirmation(self, engine: GameEngine) -> bool:
        return self.confirmation is ConfirmationPolicy.ALWAYS or (
            self.confirmation is ConfirmationPolicy.GAME_ACTIVE
            and engine.game_state == GameState.PLAYER_TURN
        )

    def __post_init__(self) -> None:
        if self.usage is None:
            object.__setattr__(self, "usage", self.name)


def handle_new(engine: GameEngine, args: list[str]) -> None:
    engine.start_game()


def handle_exit(engine: GameEngine, args: list[str]) -> None:
    sys.exit(0)


def handle_restart(engine: GameEngine, args: list[str]) -> None:
    engine.restart()


def handle_help(engine: GameEngine, args: list[str]) -> None:
    if len(args) == 0:
        print(HELP_MSG)
        return

    try:
        command = COMMANDS[args[0]]
    except KeyError:
        print(UNKNOWN_COMMAND_MSG.format_map({"command": args[0]}))
        return

    print(
        USAGE_MSG.format_map({
            "usage": command.usage,
            "description": command.description,
            "name": command.name,
        })
    )


def handle_ask(engine: GameEngine, args: list[str]) -> None:
    engine.player_ask_for_card(args[0])


def handle_status(engine: GameEngine, args: list[str]) -> None:
    engine.display_status()


def handle_sort(engine: GameEngine, args: list[str]) -> None:
    engine.sort_hand()


def handle_see(engine: GameEngine, args: list[str]) -> None:
    if args[0] == "hand":
        engine.see_computer_hand()
    elif args[0] == "deck":
        engine.see_deck()
    else:
        print(INVALID_ARGS_MSG.format_map({"usage": COMMANDS["see"].usage}))


def handle_draw(engine: GameEngine, args: list[str]) -> None:
    engine.draw_card(engine.player_hand)


def handle_give(engine: GameEngine, args: list[str]) -> None:
    if args[0] == "player":
        engine.give_card_from_deck(engine.player_hand, args[1])
    elif args[0] == "computer":
        engine.give_card_from_deck(engine.computer_hand, args[1])
    else:
        engine.give_card_from_deck(engine.player_hand, args[0])


def handle_remove(engine: GameEngine, args: list[str]) -> None:
    if args[0] == "player":
        engine.remove_card_from_hand(engine.player_hand, args[1])
    elif args[0] == "computer":
        engine.remove_card_from_hand(engine.computer_hand, args[1])
    else:
        engine.remove_card_from_hand(engine.player_hand, args[0])


COMMANDS: dict[str, Command] = {
    "new": Command(
        name="new",
        handler=handle_new,
        confirmation=ConfirmationPolicy.GAME_ACTIVE,
        description="Start a new game",
    ),
    "exit": Command(
        name="exit",
        handler=handle_exit,
        confirmation=ConfirmationPolicy.ALWAYS,
        description="Exit the program",
    ),
    "restart": Command(
        name="restart",
        handler=handle_restart,
        confirmation=ConfirmationPolicy.GAME_ACTIVE,
        description="Restart the program",
    ),
    "help": Command(
        name="help",
        handler=handle_help,
        min_args=0,
        max_args=1,
        description="Display the help menu",
    ),
    "ask": Command(
        name="ask",
        handler=handle_ask,
        allowed_states={GameState.PLAYER_TURN},
        min_args=1,
        max_args=1,
        description="Ask opponent for a card of a specified rank",
        usage="ask <rank>",
    ),
    "status": Command(
        name="status",
        handler=handle_status,
        allowed_states={GameState.PLAYER_TURN},
        description="Display the status of the turn and see your cards",
    ),
    "sort": Command(
        name="sort",
        handler=handle_sort,
        allowed_states={GameState.PLAYER_TURN},
        description="Sort your cards by rank from lowest to highest",
    ),
    "see": Command(
        name="see",
        handler=handle_see,
        allowed_states={GameState.PLAYER_TURN},
        min_args=1,
        max_args=1,
        description="[DEV] See the opponent's hand or see the deck",
        usage="see <hand | deck>",
        dev=True,
    ),
    "draw": Command(
        name="draw",
        handler=handle_draw,
        allowed_states={GameState.PLAYER_TURN},
        description="[DEV] Draw a card from the deck",
        usage="draw",
        dev=True,
    ),
    "give": Command(
        name="give",
        handler=handle_give,
        allowed_states={GameState.PLAYER_TURN},
        min_args=1,
        max_args=2,
        description="[DEV] Give any card with a specified rank from the deck to a hand",
        usage="give [player | computer] <rank>",
        dev=True,
    ),
    "remove": Command(
        name="remove",
        handler=handle_remove,
        allowed_states={GameState.PLAYER_TURN},
        min_args=1,
        max_args=2,
        description="[DEV] Remove a card with a specified rank from a hand. WARNING: THIS IS DESTRUCTIVE",
        usage="remove [player | computer] <rank>",
        dev=True,
    ),
}
