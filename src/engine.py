import random
from enum import Enum

from src.assets import Card, CardRank, Deck, Hand
from src.config import GameConfig
from src.prompts import (
    CARD_NOT_IN_DECK_MSG,
    CARD_NOT_IN_HAND_MSG,
    COMPUTER_GIVES_CARDS_MSG,
    COMPUTER_HAND_EMPTY_MSG,
    COMPUTER_HAS_BOOK_MSG,
    COMPUTER_TURN_MSG,
    DRAW_CARD_MSG,
    GO_FISH_MSG,
    INVALID_RANK_MSG,
    NEW_GAME_MSG,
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


class GameState(Enum):
    INACTIVE = 0
    PLAYER_TURN = 1
    GAME_OVER = 2


class GameEngine:
    def __init__(self, config: GameConfig) -> None:
        self.reset(GameState.INACTIVE)
        self.config = config

    def reset(self, game_state: GameState) -> None:
        self.deck = Deck()
        self.player_hand = Hand("Player")
        self.computer_hand = Hand("Computer")
        self.game_state = game_state

    def start_game(self) -> None:
        self.reset(GameState.PLAYER_TURN)
        self.deck.shuffle()
        self.player_hand.deal(self.config.starting_cards, self.deck)
        self.computer_hand.deal(self.config.starting_cards, self.deck)

        player_first = random.randrange(2) == 0
        print(NEW_GAME_MSG)
        print(
            f"You and {self.config.computer_name} have been dealt {self.config.starting_cards} cards each."
        )
        print(f"{'You' if player_first else self.config.computer_name} will go first!")

        if player_first:
            self.player_turn()
        else:
            self.computer_turn()

    def restart(self) -> None:
        self.reset(GameState.INACTIVE)
        print(WELCOME_MSG)

    def player_turn(self) -> None:
        print(PLAYER_TURN_MSG)
        self.handle_book_in_hand(self.player_hand)
        self.handle_hand_empty(self.player_hand)
        self.display_status()

    def computer_turn(self) -> None:
        print(
            COMPUTER_TURN_MSG.format_map({"computer_name": self.config.computer_name})
        )
        self.handle_book_in_hand(self.computer_hand)
        self.handle_hand_empty(self.computer_hand)
        print("[PLACEHOLDER] BOT PLAYED")

    def player_ask_for_card(self, rank: str) -> None:
        if not Card.is_valid_rank(rank):
            print(INVALID_RANK_MSG.format_map({"rank": rank}))
            return

        norm_rank = rank.strip().upper()
        card_name = CardRank(norm_rank).name.lower()
        card_plural = "es" if norm_rank == "6" else "s"

        if not self.card_rank_owned(self.player_hand, rank):
            article = Card.get_article_from_rank(CardRank(norm_rank))
            msg = UNOWNED_RANK_MSG.format_map({
                "num_cards": len(self.player_hand),
                "cards": self.player_hand,
                "article": article,
                "card_name": card_name,
            })
            print(msg)
            return

        print(
            f"You:\n  Hey {self.config.computer_name}, got any {card_name}{card_plural}?"
        )

        computer_card_ranks = [card.rank.value for card in self.computer_hand]

        if norm_rank in computer_card_ranks:
            self.handle_computer_has_card(norm_rank, card_name)
        else:
            self.handle_computer_does_not_have_card(norm_rank)

    def handle_computer_has_card(self, norm_rank: str, card_name: str) -> None:
        print(
            COMPUTER_GIVES_CARDS_MSG.format_map({
                "computer_name": self.config.computer_name
            })
        )

        cards = self.computer_hand.get_cards_of_rank(norm_rank)
        self.player_hand.add(cards)

        n = len(cards)
        card_plural = ""
        if n > 1:
            card_plural = "es" if norm_rank == "6" else "s"

        print(
            PLAYER_GOT_CARDS_MSG.format_map({
                "n": n,
                "card_name": card_name,
                "card_plural": card_plural,
                "computer_name": self.config.computer_name,
            })
        )

        self.handle_book_in_hand(self.player_hand)
        self.handle_hand_empty(self.player_hand)
        self.player_turn()

    def handle_computer_does_not_have_card(self, norm_rank: str) -> None:
        print(GO_FISH_MSG.format_map({"computer_name": self.config.computer_name}))

        drawn = self.draw_card(self.player_hand)

        if drawn.rank.value == norm_rank:
            print(PLAYER_DREW_REQUESTED_CARD_MSG)

            self.handle_book_in_hand(
                self.player_hand, after_draw=True, drawn_card=drawn
            )
            self.handle_hand_empty(self.player_hand)
            self.player_turn()
        else:
            self.computer_turn()

    def handle_book_in_hand(
        self, hand: Hand, *, after_draw: bool = False, drawn_card: Card | None = None
    ) -> None:
        if not self.has_book_in_hand(hand):
            return
        books = hand.see_books_in_hand()

        hand.make_book(books[0])
        num_books = len(hand.book_pile)

        if hand.owner == "Player":
            heading = "You have a book!"
            if after_draw:
                heading = f"Drawing the {drawn_card} gave you a book!"

            msg = PLAYER_HAS_BOOK_MSG.format_map({
                "heading": heading,
                "hand": self.player_hand,
                "book": books[0],
                "num_books": num_books,
                "book_word": "book" if num_books == 1 else "books",
            })
        else:
            computer_name = self.config.computer_name
            heading = f"{computer_name} has a book!"
            if after_draw:
                heading = f"Drawing the {drawn_card} gave {computer_name} a book!"

            msg = COMPUTER_HAS_BOOK_MSG.format_map({
                "heading": heading,
                "computer_name": computer_name,
                "book": books[0],
                "num_books": num_books,
                "book_word": "book" if num_books == 1 else "books",
            })
        print(msg)

    def has_book_in_hand(self, hand: Hand) -> bool:
        num_books = len(hand.see_books_in_hand())
        if num_books > 1:
            raise ValueError(
                f"Unreachable state: {hand.owner} should not have multiple books in their hand"
            )
        return len(hand.see_books_in_hand()) == 1

    def handle_hand_empty(self, hand: Hand) -> bool:
        """Handles a hand being empty
        Returns:
            bool: True if hand was empty, else False
        """
        if not self.hand_empty(hand):
            return False

        drawn = hand.draw(self.deck)
        article = Card.get_article_from_rank(drawn.rank)

        if hand.owner == "Player":
            print(PLAYER_HAND_EMPTY_MSG)
            name = "You"
        else:
            print(
                COMPUTER_HAND_EMPTY_MSG.format_map({
                    "computer_name": self.config.computer_name
                })
            )
            name = self.config.computer_name

        print(
            DRAW_CARD_MSG.format_map({
                "name": name,
                "article": article,
                "card": drawn,
            })
        )
        return True

    def hand_empty(self, hand: Hand) -> bool:
        return len(hand.cards) == 0

    def card_rank_owned(self, hand: Hand, rank: str) -> bool:
        norm_rank = rank.strip().upper()
        card_ranks = [card.rank.value for card in hand]
        return norm_rank in card_ranks

    def sort_hand(self) -> None:
        self.player_hand.sort()
        print(f"Your cards have been sorted: {self.player_hand}")

    def draw_card(self, hand: Hand) -> Card:
        drawn = hand.draw(self.deck)
        article = Card.get_article_from_rank(drawn.rank)
        print(
            DRAW_CARD_MSG.format_map({"card": drawn, "name": "You", "article": article})
        )
        return drawn

    def give_card_from_deck(self, hand: Hand, rank: str) -> None:
        if not Card.is_valid_rank(rank):
            print(INVALID_RANK_MSG.format_map({"rank": rank}))
            return

        norm_rank = rank.strip().upper()
        card_to_give = self.deck.remove_by_rank(norm_rank)

        if not card_to_give:
            print(CARD_NOT_IN_DECK_MSG)
            return

        hand.cards.append(card_to_give)
        print("Card given")

    def remove_card_from_hand(self, hand: Hand, rank: str) -> None:
        if not Card.is_valid_rank(rank):
            print(INVALID_RANK_MSG.format_map({"rank": rank}))
            return

        norm_rank = rank.strip().upper()
        card_to_remove = hand.remove_card_by_rank(norm_rank)

        if not card_to_remove:
            print(CARD_NOT_IN_HAND_MSG)
            return
        print("Card removed from hand")

    def see_computer_hand(self) -> None:
        print(f"[DEV] Bot hand: {self.computer_hand}")

    def see_deck(self) -> None:
        print(f"[DEV] Deck: {self.deck}")

    def display_status(self) -> None:
        player_card_word = "card" if len(self.player_hand) == 1 else "cards"
        player_book_word = "book" if len(self.player_hand.book_pile) == 1 else "books"

        computer_card_word = "card" if len(self.computer_hand) == 1 else "cards"
        computer_book_word = (
            "book" if len(self.computer_hand.book_pile) == 1 else "books"
        )

        status_msg_format = {
            "computer_name": self.config.computer_name,
            "player_hand": self.player_hand,
            "num_player_cards": len(self.player_hand),
            "num_player_books": len(self.player_hand.book_pile),
            "num_computer_cards": len(self.computer_hand),
            "num_computer_books": len(self.computer_hand.book_pile),
            "player_card_word": player_card_word,
            "computer_card_word": computer_card_word,
            "player_book_word": player_book_word,
            "computer_book_word": computer_book_word,
        }

        print(SEPARATOR)
        print(STATUS_MSG.format_map(status_msg_format))
        print(SEPARATOR)
