from typing import TYPE_CHECKING

from src.assets import Book, Card, CardRank, Hand
from src.config import GameConfig
from src.prompts import (
    COMPUTER_ASK_FOR_CARD_MSG,
    COMPUTER_DRAW_CARD_MSG,
    COMPUTER_DREW_REQUESTED_CARD_MSG,
    COMPUTER_GOT_CARDS_MSG,
    COMPUTER_HAND_EMPTY_MSG,
    COMPUTER_HAS_BOOK_MSG,
    COMPUTER_TURN_MSG,
    GIVE_CARDS_MSG,
    GO_FISH_MSG,
    INVALID_RANK_MSG,
    NEW_GAME_MSG,
    PLAYER_ASK_FOR_CARD_MSG,
    PLAYER_DRAW_CARD_MSG,
    PLAYER_DREW_REQUESTED_CARD_MSG,
    PLAYER_GOT_CARDS_MSG,
    PLAYER_HAND_EMPTY_MSG,
    PLAYER_HAS_BOOK_MSG,
    PLAYER_TURN_MSG,
    SEPARATOR,
    STATUS_MSG,
    UNOWNED_RANK_MSG,
    WELCOME_MSG,
)

if TYPE_CHECKING:
    from src.engine import GameEngine


def _get_card_plural(rank: CardRank) -> str:
    return "es" if rank.value == "6" else "s"


class DisplayEngine:
    def __init__(self, config: GameConfig) -> None:
        self.config = config
        self.computer_name = config.computer_name

    def display_new_game_msg(self, player_first: bool) -> None:
        starting_player = "You" if player_first else self.config.computer_name
        msg = NEW_GAME_MSG.format_map({
            "computer_name": self.config.computer_name,
            "cards": self.config.starting_cards,
            "starting_player": starting_player,
        })
        print(msg)

    def display_welcome_msg(self) -> None:
        print(WELCOME_MSG)

    def display_player_turn_msg(self) -> None:
        print(PLAYER_TURN_MSG)

    def display_computer_turn_msg(self) -> None:
        print(
            COMPUTER_TURN_MSG.format_map({"computer_name": self.config.computer_name})
        )

    def display_invalid_rank_msg(self, rank: str) -> None:
        print(INVALID_RANK_MSG.format_map({"rank": rank}))

    def display_unowned_rank_msg(self, hand: Hand, rank: CardRank) -> None:
        article = Card.get_article_from_rank(rank)
        card_name = rank.name.lower()
        msg = UNOWNED_RANK_MSG.format_map({
            "num_cards": len(hand),
            "cards": hand,
            "article": article,
            "card_name": card_name,
        })
        print(msg)

    def display_player_ask_for_card_msg(self, rank: CardRank) -> None:
        card_name = rank.name.lower()
        msg = PLAYER_ASK_FOR_CARD_MSG.format_map({
            "computer_name": self.computer_name,
            "card_name": card_name,
            "card_plural": _get_card_plural(rank),
        })
        print(msg)

    def display_got_cards_msg(self, cards: list[Card], *, player: bool) -> None:
        msg = PLAYER_GOT_CARDS_MSG if player else COMPUTER_GOT_CARDS_MSG

        rank = cards[0].rank
        msg = msg.format_map({
            "computer_name": self.computer_name,
            "n": len(cards),
            "card_name": rank.name.lower(),
            "card_plural": _get_card_plural(rank),
        })
        print(msg)

    def display_go_fish_msg(self, player: str, opponent: str) -> None:
        msg = GO_FISH_MSG.format_map({"player": player, "opponent": opponent})
        print(msg)

    def display_player_drew_requested_card_msg(self) -> None:
        print(PLAYER_DREW_REQUESTED_CARD_MSG)

    def display_computer_drew_requested_card_msg(self) -> None:
        msg = COMPUTER_DREW_REQUESTED_CARD_MSG.format_map({
            "computer_name": self.computer_name
        })
        print(msg)

    def display_computer_ask_for_card_msg(self, rank: CardRank) -> None:
        msg = COMPUTER_ASK_FOR_CARD_MSG.format_map({
            "computer_name": self.computer_name,
            "card_name": rank.name.lower(),
            "card_plural": _get_card_plural(rank),
        })
        print(msg)

    def display_give_cards_msg(self, opponent: str) -> None:
        msg = GIVE_CARDS_MSG.format_map({"opponent": opponent})
        print(msg)

    def display_player_has_book_msg(self, heading: str, hand: Hand, book: Book) -> None:
        num_books = len(hand.book_pile)
        msg = PLAYER_HAS_BOOK_MSG.format_map({
            "heading": heading,
            "hand": hand,
            "book": book,
            "num_books": num_books,
            "book_word": "book" if num_books == 1 else "books",
        })
        print(msg)

    def display_computer_has_book_msg(
        self, heading: str, hand: Hand, book: Book
    ) -> None:
        num_books = len(hand.book_pile)
        msg = COMPUTER_HAS_BOOK_MSG.format_map({
            "heading": heading,
            "computer_name": self.computer_name,
            "book": book,
            "num_books": num_books,
            "book_word": "book" if num_books == 1 else "books",
        })
        print(msg)

    def display_player_hand_empty_msg(self) -> None:
        print(PLAYER_HAND_EMPTY_MSG)

    def display_computer_hand_empty_msg(self) -> None:
        msg = COMPUTER_HAND_EMPTY_MSG.format_map({"computer_name": self.computer_name})
        print(msg)

    def display_player_draw_card_msg(self, drawn: Card) -> None:
        msg = PLAYER_DRAW_CARD_MSG.format_map({
            "card": drawn,
            "article": Card.get_article_from_rank(drawn.rank),
        })
        print(msg)

    def display_computer_draw_card_msg(self) -> None:
        msg = COMPUTER_DRAW_CARD_MSG.format_map({"computer_name": self.computer_name})
        print(msg)

    def display_status_msg(self, engine: GameEngine) -> None:
        player_card_word = "card" if len(engine.player_hand) == 1 else "cards"
        player_book_word = "book" if len(engine.player_hand.book_pile) == 1 else "books"

        computer_card_word = "card" if len(engine.computer_hand) == 1 else "cards"
        computer_book_word = (
            "book" if len(engine.computer_hand.book_pile) == 1 else "books"
        )

        status_msg_format = {
            "computer_name": engine.config.computer_name,
            "player_hand": engine.player_hand,
            "num_player_cards": len(engine.player_hand),
            "num_player_books": len(engine.player_hand.book_pile),
            "num_computer_cards": len(engine.computer_hand),
            "num_computer_books": len(engine.computer_hand.book_pile),
            "player_card_word": player_card_word,
            "computer_card_word": computer_card_word,
            "player_book_word": player_book_word,
            "computer_book_word": computer_book_word,
        }

        print(SEPARATOR)
        print(STATUS_MSG.format_map(status_msg_format))
        print(SEPARATOR)
