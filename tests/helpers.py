from src.assets import Card, CardRank, CardSuit, Deck
from src.engine import GameEngine


def make_card(rank: str | CardRank, suit: CardSuit = CardSuit.CLUBS) -> Card:
    card_rank = rank if isinstance(rank, CardRank) else CardRank(rank)
    return Card(suit, card_rank)


def make_book(rank: str | CardRank) -> tuple[Card, Card, Card, Card]:
    return (
        make_card(rank, CardSuit.CLUBS),
        make_card(rank, CardSuit.DIAMONDS),
        make_card(rank, CardSuit.HEARTS),
        make_card(rank, CardSuit.SPADES),
    )


def set_deck(engine: GameEngine, cards: list[Card]) -> Deck:
    engine.deck = Deck(cards)
    return engine.deck
