import random
from enum import Enum

from src.assets import Card, CardRank, Deck, Hand
from src.config import GameConfig
from src.display import DisplayEngine
from src.prompts import (
    CARD_NOT_IN_DECK_MSG,
    CARD_NOT_IN_HAND_MSG,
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
        self.display = DisplayEngine(config)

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

        self.display.display_new_game_msg(player_first)

        if player_first:
            self.player_turn()
        else:
            self.computer_turn()

    def restart(self) -> None:
        self.reset(GameState.INACTIVE)
        self.display.display_welcome_msg()

    def player_turn(self) -> None:
        self.display.display_player_turn_msg()
        self.handle_book_in_hand(self.player_hand)
        try:
            self.handle_hand_empty(self.player_hand)
        except GameOver:
            return
        self.display.display_status_msg(self)

    def computer_turn(self) -> None:
        self.display.display_computer_turn_msg()
        self.handle_book_in_hand(self.computer_hand)
        try:
            self.handle_hand_empty(self.computer_hand)
        except GameOver:
            return
        self.computer_ask_for_card()

    def player_ask_for_card(self, rank: str) -> None:
        if not Card.is_valid_rank(rank):
            self.display.display_invalid_rank_msg(rank)
            return

        norm_rank = rank.strip().upper()
        card_rank = CardRank(norm_rank)

        if not self.card_rank_owned(self.player_hand, card_rank):
            self.display.display_unowned_rank_msg(self.player_hand, card_rank)
            return

        self.display.display_player_ask_for_card_msg(card_rank)

        computer_card_ranks = [card.rank.value for card in self.computer_hand]

        if card_rank.value in computer_card_ranks:
            self.handle_computer_has_card(card_rank)
        else:
            self.handle_computer_does_not_have_card(card_rank)

    def handle_computer_has_card(self, card_rank: CardRank) -> None:
        cards = self.computer_hand.get_cards_of_rank(card_rank)
        self.player_hand.add(cards)

        self.display.display_give_cards_msg(self.config.computer_name)
        self.display.display_got_cards_msg(cards, player=True)

        self.handle_book_in_hand(self.player_hand)
        try:
            if self.handle_hand_empty(self.player_hand):
                self.computer_turn()
            else:
                self.player_turn()
        except GameOver:
            return

    def handle_computer_does_not_have_card(self, card_rank: CardRank) -> None:
        self.display.display_go_fish_msg("You", self.config.computer_name)

        drawn = self.draw_card(self.player_hand)
        if drawn is None:
            return self.handle_deck_empty(self.player_hand)

        if drawn.rank.value == card_rank.value:
            self.handle_player_drew_requested_card(drawn)
        else:
            self.handle_book_in_hand(self.player_hand)
            try:
                self.handle_hand_empty(self.player_hand)
            except GameOver:
                return
            self.computer_turn()

    def handle_player_drew_requested_card(self, drawn: Card) -> None:
        self.display.display_player_drew_requested_card_msg()

        self.handle_book_in_hand(self.player_hand, after_draw=True, drawn_card=drawn)
        try:
            if self.handle_hand_empty(self.player_hand):
                self.computer_turn()
            else:
                self.player_turn()
        except GameOver:
            return

    def computer_ask_for_card(self) -> None:
        # Set comprehension so multiple of same rank doesn't increase chance to be chosen
        ranks_in_hand = list({card.rank for card in self.computer_hand})
        rank = random.choice(ranks_in_hand)

        self.display.display_computer_ask_for_card_msg(rank)

        player_card_ranks = [card.rank for card in self.player_hand]

        if rank in player_card_ranks:
            self.handle_player_has_card(rank)
        else:
            self.handle_player_does_not_have_card(rank)

    def handle_player_has_card(self, rank: CardRank) -> None:
        cards = self.player_hand.get_cards_of_rank(rank)
        self.computer_hand.add(cards)

        self.display.display_give_cards_msg("You")
        self.display.display_got_cards_msg(cards, player=False)

        self.handle_book_in_hand(self.computer_hand)
        try:
            if self.handle_hand_empty(self.computer_hand):
                self.player_turn()
            else:
                self.computer_turn()
        except GameOver:
            return

    def handle_player_does_not_have_card(self, rank: CardRank) -> None:
        self.display.display_go_fish_msg(self.config.computer_name, "You")

        drawn = self.draw_card(self.computer_hand)
        if drawn is None:
            return self.handle_deck_empty(self.computer_hand)

        if drawn.rank.value == rank.value:
            self.handle_computer_drew_requested_card(drawn)
        else:
            self.handle_book_in_hand(self.computer_hand)
            try:
                self.handle_hand_empty(self.computer_hand)
            except GameOver:
                return
            self.player_turn()

    def handle_computer_drew_requested_card(self, drawn: Card) -> None:
        self.display.display_computer_drew_requested_card_msg()

        self.handle_book_in_hand(self.computer_hand, after_draw=True, drawn_card=drawn)
        try:
            if self.handle_hand_empty(self.computer_hand):
                self.player_turn()
            else:
                self.computer_turn()
        except GameOver:
            return

    def handle_book_in_hand(
        self, hand: Hand, *, after_draw: bool = False, drawn_card: Card | None = None
    ) -> None:
        if not self.has_book_in_hand(hand):
            return
        books = hand.see_books_in_hand()
        book = books[0]

        hand.make_book(book)

        if hand.owner == "Player":
            heading = "You have a book!"
            if after_draw:
                heading = f"Drawing the {drawn_card} gave you a book!"

            self.display.display_player_has_book_msg(heading, self.player_hand, book)
        else:
            computer_name = self.config.computer_name
            heading = f"{computer_name} has a book!"
            if after_draw:
                heading = f"Drawing the {drawn_card} gave {computer_name} a book!"

            self.display.display_computer_has_book_msg(
                heading, self.computer_hand, book
            )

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

        if hand.owner == "Player":
            self.display.display_player_hand_empty_msg()
            self.display.display_player_draw_card_msg(drawn)
        else:
            self.display.display_computer_hand_empty_msg()
            self.display.display_computer_draw_card_msg()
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

    def card_rank_owned(self, hand: Hand, rank: CardRank) -> bool:
        card_values = [card.rank.value for card in hand]
        return rank.value in card_values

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

        if hand.owner == "Player":
            self.display.display_player_draw_card_msg(drawn)
        else:
            self.display.display_computer_draw_card_msg()
        return drawn

    def give_card_from_deck(self, hand: Hand, rank: str) -> None:
        if not Card.is_valid_rank(rank):
            self.display.display_invalid_rank_msg(rank)
            return

        norm_rank = rank.strip().upper()
        card_rank = CardRank(norm_rank)

        card_to_give = self.deck.remove_by_rank(card_rank)

        if not card_to_give:
            print(CARD_NOT_IN_DECK_MSG)
            return

        hand.cards.append(card_to_give)
        print("Card given")

    def remove_card_from_hand(self, hand: Hand, rank: str) -> None:
        if not Card.is_valid_rank(rank):
            self.display.display_invalid_rank_msg(rank)
            return

        norm_rank = rank.strip().upper()
        card_rank = CardRank(norm_rank)

        card_to_remove = hand.remove_card_by_rank(card_rank)

        if not card_to_remove:
            print(CARD_NOT_IN_HAND_MSG)
            return
        print("Card removed from hand")

    def see_computer_hand(self) -> None:
        print(f"[DEV] Bot hand: {self.computer_hand}")

    def see_deck(self) -> None:
        print(f"[DEV] Deck: {self.deck}")
