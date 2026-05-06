import random
from enum import Enum

from src.assets import Card, CardRank, Deck, Hand
from src.config import GameConfig
from src.prompts import (
    CARD_NOT_IN_DECK_MSG,
    CARD_NOT_IN_HAND_MSG,
    COMPUTER_DRAW_CARD_MSG,
    COMPUTER_DREW_REQUESTED_CARD_MSG,
    COMPUTER_GIVES_CARDS_MSG,
    COMPUTER_GOT_CARDS_MSG,
    COMPUTER_HAND_EMPTY_MSG,
    COMPUTER_HAS_BOOK_MSG,
    COMPUTER_TURN_MSG,
    DRAW_CARD_MSG,
    GO_FISH_MSG,
    INVALID_RANK_MSG,
    NEW_GAME_MSG,
    PLAYER_DREW_REQUESTED_CARD_MSG,
    PLAYER_GIVES_CARDS_MSG,
    PLAYER_GOT_CARDS_MSG,
    PLAYER_HAND_EMPTY_MSG,
    PLAYER_HAS_BOOK_MSG,
    PLAYER_TURN_MSG,
    SEPARATOR,
    STATUS_MSG,
    UNOWNED_RANK_MSG,
    WELCOME_MSG,
)


class GameOver(Exception):
    def __init__(self, msg: str) -> None:
        super().__init__(f"Game over: {msg}")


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
        print(
            f"{'You' if player_first else self.config.computer_name} will go first!\n"
        )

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
        try:
            self.handle_hand_empty(self.player_hand)
        except GameOver:
            return
        self.display_status()

    def computer_turn(self) -> None:
        print(
            COMPUTER_TURN_MSG.format_map({"computer_name": self.config.computer_name})
        )
        self.handle_book_in_hand(self.computer_hand)
        try:
            self.handle_hand_empty(self.computer_hand)
        except GameOver:
            return
        self.computer_ask_for_card()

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
        try:
            if self.handle_hand_empty(self.player_hand):
                self.computer_turn()
            else:
                self.player_turn()
        except GameOver:
            return

    def handle_computer_does_not_have_card(self, norm_rank: str) -> None:
        print(
            GO_FISH_MSG.format_map({
                "opponent": self.config.computer_name,
                "player": "You",
            })
        )

        drawn = self.draw_card(self.player_hand)
        if drawn is None:
            return self.handle_deck_empty(self.player_hand)

        if drawn.rank.value == norm_rank:
            print(PLAYER_DREW_REQUESTED_CARD_MSG)

            self.handle_book_in_hand(
                self.player_hand, after_draw=True, drawn_card=drawn
            )
            try:
                if self.handle_hand_empty(self.player_hand):
                    self.computer_turn()
                else:
                    self.player_turn()
            except GameOver:
                return
        else:
            self.handle_book_in_hand(self.player_hand)
            try:
                self.handle_hand_empty(self.player_hand)
            except GameOver:
                return
            self.computer_turn()

    def computer_ask_for_card(self) -> None:
        # Set comprehension so multiple of same rank doesn't increase chance to be chosen
        ranks_in_hand = list({card.rank.value for card in self.computer_hand})
        rank = random.choice(ranks_in_hand)

        card_name = CardRank(rank).name.lower()
        card_plural = "es" if rank == "6" else "s"

        print(
            f"{self.config.computer_name}:\n  Hey, you got any {card_name}{card_plural}?"
        )

        player_card_ranks = [card.rank.value for card in self.player_hand]

        if rank in player_card_ranks:
            self.handle_player_has_card(rank, card_name, card_plural)
        else:
            self.handle_player_does_not_have_card(rank)

    def handle_player_has_card(
        self, rank: str, card_name: str, card_plural: str
    ) -> None:
        print(PLAYER_GIVES_CARDS_MSG)

        cards = self.player_hand.get_cards_of_rank(rank)
        self.computer_hand.add(cards)

        n = len(cards)
        if n == 1:
            card_plural = ""

        print(
            COMPUTER_GOT_CARDS_MSG.format_map({
                "computer_name": self.config.computer_name,
                "n": n,
                "card_name": card_name,
                "card_plural": card_plural,
            })
        )

        self.handle_book_in_hand(self.computer_hand)
        try:
            if self.handle_hand_empty(self.computer_hand):
                self.player_turn()
            else:
                self.computer_turn()
        except GameOver:
            return

    def handle_player_does_not_have_card(self, rank: str) -> None:
        print(
            GO_FISH_MSG.format_map({
                "opponent": "You",
                "player": self.config.computer_name,
            })
        )

        drawn = self.draw_card(self.computer_hand)
        if drawn is None:
            return self.handle_deck_empty(self.computer_hand)

        if drawn.rank.value == rank:
            print(
                COMPUTER_DREW_REQUESTED_CARD_MSG.format_map({
                    "computer_name": self.config.computer_name
                })
            )

            self.handle_book_in_hand(
                self.computer_hand, after_draw=True, drawn_card=drawn
            )
            try:
                if self.handle_hand_empty(self.computer_hand):
                    self.player_turn()
                else:
                    self.computer_turn()
            except GameOver:
                return
        else:
            self.handle_book_in_hand(self.computer_hand)
            try:
                self.handle_hand_empty(self.computer_hand)
            except GameOver:
                return
            self.player_turn()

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
            bool: True if hand was empty, False if it wasn't
        """
        if not self.hand_empty(hand):
            return False

        drawn = hand.draw(self.deck)
        if drawn is None:
            # Game is over
            self.handle_deck_empty(hand=hand, hand_empty=True)
            raise GameOver(f"{hand.owner}'s hand and deck are both empty")

        article = Card.get_article_from_rank(drawn.rank)

        if hand.owner == "Player":
            print(PLAYER_HAND_EMPTY_MSG)
            print(DRAW_CARD_MSG.format_map({"card": drawn, "article": article}))
        else:
            name = self.config.computer_name
            print(COMPUTER_HAND_EMPTY_MSG.format_map({"computer_name": name}))
            print(COMPUTER_DRAW_CARD_MSG.format_map({"computer_name": name}))
        return True

    def hand_empty(self, hand: Hand) -> bool:
        return len(hand.cards) == 0

    def handle_deck_empty(self, hand: Hand, *, hand_empty: bool = False) -> None:
        if hand_empty:
            if hand.owner == "Player":
                print("Both your hand and the deck are empty, so the game is over!")
            else:
                print(
                    f"Both {self.config.computer_name}'s hand and the deck are empty, so the game is over!"
                )
            self.end_game()
        else:
            name = "you" if hand.owner == "Player" else self.config.computer_name
            print(f"The deck is empty, so {name} can't draw a card.")
            if hand.owner == "Player":
                self.computer_turn()
            else:
                self.player_turn()

    def end_game(self) -> None:
        print("\nGame over!")

        player_books = len(self.player_hand.book_pile)
        player_book_word = "book" if player_books == 1 else "books"
        computer_books = len(self.computer_hand.book_pile)
        computer_book_word = "book" if computer_books == 1 else "books"

        winner = "You" if player_books > computer_books else self.config.computer_name
        print(
            f"You had {player_books} {player_book_word}, and {self.config.computer_name} had {computer_books} {computer_book_word}."
        )
        print(f"The winner is: {winner}!")
        print("\nTo start a new game, type 'new'. To exit the program, type 'exit'.")
        self.game_state = GameState.GAME_OVER

    def card_rank_owned(self, hand: Hand, rank: str) -> bool:
        norm_rank = rank.strip().upper()
        card_ranks = [card.rank.value for card in hand]
        return norm_rank in card_ranks

    def sort_hand(self) -> None:
        self.player_hand.sort()
        print(f"Your cards have been sorted: {self.player_hand}")

    def draw_card(self, hand: Hand) -> Card | None:
        """Draw a card from the deck and add it to `hand`. If the deck is empty, returns None
        Returns:
            Card | None: The drawn card, or None if deck is empty
        """
        drawn = hand.draw(self.deck)
        if drawn is None:
            return None

        article = Card.get_article_from_rank(drawn.rank)
        if hand.owner == "Player":
            print(
                DRAW_CARD_MSG.format_map({
                    "card": drawn,
                    "name": "You",
                    "article": article,
                })
            )
        else:
            print(
                COMPUTER_DRAW_CARD_MSG.format_map({
                    "computer_name": self.config.computer_name
                })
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
