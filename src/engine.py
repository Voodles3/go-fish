import random
import sys
from enum import Enum

from src.assets import Card, CardRank, Deck, DiscardPile, Hand
from src.prompts import (
    COMPUTER_NAME,
    CURSOR,
    HELP_MESSAGE,
    NEW_GAME_MESSAGE,
    NUM_CARDS,
    SEPARATOR,
    TURN_MESSAGE,
    WELCOME_MESSAGE,
)


class GameState(Enum):
    INACTIVE = 0
    PLAYER_TURN = 1
    GAME_OVER = 2


inactive_commands = ["new", "exit", "restart", "help"]
turn_commands = ["new", "exit", "restart", "help", "ask", "status", "see", "sort"]


def restart(engine: "GameEngine") -> None:
    engine.reset(GameState.INACTIVE)
    print(WELCOME_MESSAGE)
    handle_user_input(engine)


def start_new_game(engine: "GameEngine") -> None:
    engine.start_game()


def handle_user_input(engine: "GameEngine") -> None:
    if engine.game_state == GameState.PLAYER_TURN:
        commands = turn_commands
    else:
        commands = inactive_commands

    user_input = input(CURSOR).strip().lower()
    if not user_input:
        return handle_user_input(engine)

    parts = user_input.split()
    command = parts[0]
    args = parts[1:] if len(parts) > 1 else None

    if command not in commands:
        print(
            f"Invalid command: '{user_input.split()[0]}'\nType 'help' to view available commands\n"
        )
        return handle_user_input(engine)
    elif command != "ask" and args is not None:
        str_args = " ".join(args)
        print(
            f"Invalid arguments for command `{command}`: {str_args}\nType 'help' to view available commands\n"
        )
        return handle_user_input(engine)

    if command == "help":
        print(HELP_MESSAGE)
        handle_user_input(engine)

    elif command == "exit":
        if engine.game_state == GameState.PLAYER_TURN and not get_confirmation():
            return handle_user_input(engine)
        sys.exit(0)

    elif command == "new":
        if engine.game_state == GameState.PLAYER_TURN and not get_confirmation():
            return handle_user_input(engine)
        start_new_game(engine)

    elif command == "restart":
        if engine.game_state == GameState.PLAYER_TURN and not get_confirmation():
            return handle_user_input(engine)
        restart(engine)

    elif command == "status":
        engine.display_status()

    elif command == "ask":
        if args is None or len(args) > 1:
            print(
                "Error: `ask` command requires 1 argument\nType `help` to view usage\n"
            )
            return handle_user_input(engine)

        engine.ask_for_card(args[0])

    elif command == "sort":
        engine.player_hand.sort()
        print(f"Your cards have been sorted: {engine.player_hand}")
        return handle_user_input(engine)

    elif command == "see":  # DEV COMMAND
        print(f"[DEV] Bot hand: {engine.computer_hand}")
        return handle_user_input(engine)


def get_confirmation() -> bool:
    user_input = input("Are you sure? (y/n) ").strip().lower()
    if user_input not in ["y", "n"]:
        print("Operation canceled\n")
        return False
    return user_input == "y"


class GameEngine:
    def __init__(self) -> None:
        self.reset(GameState.INACTIVE)

    def reset(self, game_state: GameState) -> None:
        self.deck = Deck()
        self.discard_pile = DiscardPile()
        self.player_hand = Hand()
        self.computer_hand = Hand()
        self.player_books = 0
        self.computer_books = 0
        self.game_state = game_state

    def start_game(self) -> None:
        self.reset(GameState.PLAYER_TURN)
        self.deck.shuffle()
        self.player_hand.deal(NUM_CARDS, self.deck)
        self.computer_hand.deal(NUM_CARDS, self.deck)

        player_first = random.randrange(2) == 0
        print(NEW_GAME_MESSAGE)
        print(f"You and {COMPUTER_NAME} have been dealt {NUM_CARDS} cards each.")
        print(f"{'You' if player_first else COMPUTER_NAME} will go first!")
        print(SEPARATOR)

        self.player_turn()
        # if player_first:
        #     self.player_turn()
        # else:
        #     self.computer_turn()

    def player_turn(self) -> None:

        print(TURN_MESSAGE)
        self.display_status()
        handle_user_input(self)

    def computer_turn(self) -> None:
        pass

    def ask_for_card(self, rank: str) -> None:
        rank = rank.strip().upper()
        if not Card.is_valid_rank(rank):
            print(f"Invalid card rank: '{rank}'")
            return handle_user_input(self)

        player_card_ranks = [card.rank.value for card in self.player_hand]
        if rank not in player_card_ranks:
            print("Error: you can't ask for a rank you don't have!")
            print(
                f"- You currently have {len(self.player_hand)} cards: {self.player_hand}"
            )
            print("Tip: type 'status' to view the full turn status")
            return handle_user_input(self)

        card_name = CardRank(rank).name.lower()
        card_plural = "es" if rank == "6" else "s"
        print(f"You:\n  Hey {COMPUTER_NAME}, got any {card_name}{card_plural}?")

        computer_card_ranks = [card.rank.value for card in self.computer_hand]
        if rank in computer_card_ranks:
            print(f"{COMPUTER_NAME}:\n  Yeah... Here you go.")
            cards = self.computer_hand.get_cards_of_rank(rank)
            self.player_hand.add(cards)
            n = len(cards)
            if n > 1:
                card_plural = ""
            print(
                f"You got {n} {card_name}{card_plural} from {COMPUTER_NAME} and get to go again!"
            )
            print(SEPARATOR)
            self.player_turn()
        else:
            print(f"{COMPUTER_NAME}:\n  Nope! Go fish!")
            print("You:\n  Aw man...")
            drawn = self.player_hand.draw(self.deck)
            print(f"You drew a {drawn}")
            print(SEPARATOR)
            self.computer_turn()

    def display_status(self) -> None:
        print(f"- You have {len(self.player_hand)} cards: {self.player_hand}")
        print(f"- {COMPUTER_NAME} has {len(self.computer_hand)} cards")
        print(f"\n- You have {self.player_books} books")
        print(f"- {COMPUTER_NAME} has {self.computer_books} books")
        print("\nIt's your turn.")
        handle_user_input(self)
