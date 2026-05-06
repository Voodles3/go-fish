import random
from enum import Enum
from typing import Iterator, Literal


class CardRank(Enum):
    ACE = "A"
    TWO = "2"
    THREE = "3"
    FOUR = "4"
    FIVE = "5"
    SIX = "6"
    SEVEN = "7"
    EIGHT = "8"
    NINE = "9"
    TEN = "10"
    JACK = "J"
    QUEEN = "Q"
    KING = "K"


class CardSuit(Enum):
    CLUBS = "♣"
    DIAMONDS = "♦"
    HEARTS = "♥"
    SPADES = "♠"


type Book = tuple[Card, Card, Card, Card]


def _see_cards_of_rank(cards: list["Card"], rank: str) -> list["Card"]:
    rank = rank.strip().upper()
    if not Card.is_valid_rank(rank):
        raise ValueError(f"Invalid card rank: {rank}")
    matches = []
    for card in cards:
        if card.rank.value == rank:
            matches.append(card)
    return matches


class Card:
    def __init__(self, suit: CardSuit, rank: CardRank) -> None:
        self.rank = rank
        self.suit = suit

    def __str__(self) -> str:
        return f"{self.rank.value}{self.suit.value}"

    def __repr__(self) -> str:
        return f"{self.rank.value}{self.suit.value}"

    @staticmethod
    def is_valid_rank(rank: str) -> bool:
        return rank.strip().upper() in CardRank

    @staticmethod
    def get_article_from_rank(rank: CardRank) -> str:
        return "an" if rank.value in ["8", "A"] else "a"


class Deck:
    def __init__(self, custom_contents: list[Card] | None = None) -> None:
        self.cards: list[Card] = []

        if custom_contents:
            self.cards = custom_contents.copy()
        else:
            for suit in CardSuit:
                for rank in CardRank:
                    self.cards.append(Card(suit, rank))

    def shuffle(self) -> None:
        random.shuffle(self.cards)

    def draw(self) -> Card | None:
        """Remove and return the top card from the Deck. If the Deck is empty, returns None.
        Returns:
            Card | None: The drawn card, or None if empty
        """
        if len(self.cards) == 0:
            return None
        return self.cards.pop()

    def deal(self, count: int) -> list[Card]:
        length = len(self.cards)
        if length < count:
            raise ValueError("Not enough cards in the deck!")
        cards = self.cards[length - count :]
        self.cards = self.cards[: length - count]
        return cards

    def remove_by_rank(self, rank: str, view_only: bool = False) -> Card | None:
        """Remove and return the first card of specified rank
        Parameters:
            rank (str): The rank to give
            view_only (bool): If True, the card will not be removed
        Returns:
            Card | None: The card given, or None if not found
        """
        matches = _see_cards_of_rank(self.cards, rank)
        if not matches:
            return None
        match = matches[-1]
        if not view_only:
            self.cards.remove(match)
        return match

    def __str__(self) -> str:
        if len(self) == 0:
            return "[Empty]"
        return " ".join(str(card) for card in self.cards)

    def __len__(self) -> int:
        return len(self.cards)


class BookPile:
    def __init__(self) -> None:
        self.books: list[Book] = []

    def add_book(self, book: Book) -> None:
        self.books.append(book)

    def __len__(self) -> int:
        return len(self.books)


class Hand:
    def __init__(
        self, owner: Literal["Player", "Computer"], cards: list[Card] | None = None
    ) -> None:
        self.owner = owner
        self.cards = cards or []
        self.book_pile = BookPile()

    def make_book(self, book: Book) -> None:
        for card in book:
            if card not in self.cards:
                raise ValueError("This book has a card that is not in your hand!")
            self.cards.remove(card)

        self.book_pile.add_book(book)

    def draw(self, deck: Deck) -> Card | None:
        """Remove the top card from the Deck and add it to the Hand. If the deck is empty, returns None
        Returns:
            Card | None: The drawn card, or None if deck is empty.
        """
        drawn_card = deck.draw()
        if drawn_card is None:
            return None
        self.cards.append(drawn_card)
        self.sort()
        return drawn_card

    def deal(self, count: int, deck: Deck) -> None:
        self.cards.extend(deck.deal(count))
        self.sort()

    def add(self, cards: list[Card]) -> None:
        self.cards.extend(cards)
        self.sort()

    def get_cards_of_rank(self, rank: str, view_only: bool = False) -> list[Card]:
        matches = _see_cards_of_rank(self.cards, rank)
        if not view_only:
            for card in matches:
                self.cards.remove(card)
        return matches

    def remove_card_by_rank(self, rank: str) -> Card | None:
        matches = _see_cards_of_rank(self.cards, rank)
        if not matches:
            return None
        match = matches[-1]
        self.cards.remove(match)
        return match

    def see_books_in_hand(self) -> list[Book]:
        # Mypy sees that when I append the tuple to out it could be wrong length for a Book
        # However, it's impossible for the tuple length to be anything but 4 due to the if statement
        # Constructing the tuple by referencing each index of the cards list would be messy
        # Therefore, I ignore the return value type in this method to keep mypy happy
        out = []
        for rank in [rank.value for rank in CardRank]:
            cards = self.get_cards_of_rank(rank, view_only=True)
            if len(cards) == 4:
                out.append(tuple(cards))
        return out  # type: ignore[return-value]

    def sort(self) -> None:
        rank_order = {rank: index for index, rank in enumerate(CardRank)}
        self.cards.sort(key=lambda card: rank_order[card.rank])

    def __str__(self) -> str:
        if len(self) == 0:
            return "[Empty]"
        return " ".join(str(card) for card in self.cards)

    def __len__(self) -> int:
        return len(self.cards)

    def __iter__(self) -> Iterator[Card]:
        return iter(self.cards)
