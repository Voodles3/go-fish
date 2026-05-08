import pytest

from src.assets import Card, CardRank, CardSuit, Deck, Hand

from .helpers import make_book, make_card


def test_card_string_representation_and_rank_validation() -> None:
    card = Card(CardSuit.SPADES, CardRank.ACE)

    assert str(card) == f"A{CardSuit.SPADES.value}"
    assert repr(card) == str(card)
    assert Card.is_valid_rank(" a ")
    assert Card.is_valid_rank("10")
    assert not Card.is_valid_rank("1")
    assert not Card.is_valid_rank("joker")


def test_default_deck_contains_one_card_for_each_rank_and_suit() -> None:
    deck = Deck()

    assert len(deck) == 52
    assert {(card.rank, card.suit) for card in deck.cards} == {
        (rank, suit) for suit in CardSuit for rank in CardRank
    }


def test_custom_deck_copies_the_container_and_preserves_card_order() -> None:
    cards = [make_card("A"), make_card("2")]
    deck = Deck(cards)
    cards.append(make_card("3"))

    assert deck.cards == cards[:2]
    assert len(deck) == 2
    assert str(deck) == f"A{CardSuit.CLUBS.value} 2{CardSuit.CLUBS.value}"


def test_empty_deck_string_representation() -> None:
    deck = Deck([make_card("A")])
    deck.draw()

    assert str(deck) == "[Empty]"


def test_deck_draw_pops_from_top_and_rejects_empty_decks() -> None:
    ace = make_card("A")
    two = make_card("2")
    deck = Deck([ace, two])

    assert deck.draw() is two
    assert deck.draw() is ace
    assert deck.draw() is None


def test_deck_deal_removes_requested_cards_from_top() -> None:
    ace = make_card("A")
    two = make_card("2")
    three = make_card("3")
    deck = Deck([ace, two, three])

    assert deck.deal(2) == [two, three]
    assert deck.cards == [ace]
    with pytest.raises(ValueError, match="Not enough cards"):
        deck.deal(2)


def test_deck_remove_by_rank_removes_or_views_last_matching_card_until_none() -> None:
    ace_clubs = make_card("A")
    two = make_card("2")
    ace_spades = make_card("A", CardSuit.SPADES)
    deck = Deck([ace_clubs, two, ace_spades])

    assert deck.remove_by_rank(CardRank("A"), view_only=True) is ace_spades
    assert deck.cards == [ace_clubs, two, ace_spades]
    assert deck.remove_by_rank(CardRank("A")) is ace_spades
    assert deck.cards == [ace_clubs, two]
    assert deck.remove_by_rank(CardRank("A")) is ace_clubs
    assert deck.cards == [two]
    assert deck.remove_by_rank(CardRank("A")) is None


def test_hand_draw_deal_add_len_iter_and_string() -> None:
    ace = make_card("A")
    two = make_card("2")
    three = make_card("3")
    deck = Deck([ace, two, three])
    hand = Hand("Player")

    hand.deal(2, deck)
    assert list(hand) == [two, three]
    assert len(hand) == 2
    assert str(hand) == f"2{CardSuit.CLUBS.value} 3{CardSuit.CLUBS.value}"

    drawn = hand.draw(deck)
    assert drawn is ace
    assert list(hand) == [ace, two, three]

    extra_card = make_card("4")
    hand.add([extra_card])
    assert list(hand)[-1] is extra_card


def test_hand_get_cards_of_rank_can_view_without_mutating() -> None:
    cards = [make_card("A"), make_card("2"), make_card("A", CardSuit.HEARTS)]
    hand = Hand("Player", cards.copy())

    matches = hand.get_cards_of_rank(CardRank("A"), view_only=True)

    assert matches == [cards[0], cards[2]]
    assert hand.cards == cards


def test_hand_get_cards_of_rank_removes_all_matching_cards() -> None:
    cards = [
        make_card("A"),
        make_card("A", CardSuit.DIAMONDS),
        make_card("2"),
        make_card("A", CardSuit.HEARTS),
    ]
    hand = Hand("Player", cards.copy())

    matches = hand.get_cards_of_rank(CardRank("A"))

    assert matches == [cards[0], cards[1], cards[3]]
    assert hand.cards == [cards[2]]


def test_card_rank_rejects_invalid_value() -> None:
    with pytest.raises(ValueError, match="'blong' is not a valid CardRank"):
        CardRank("blong")


def test_hand_remove_card_by_rank_removes_last_match_or_returns_none() -> None:
    ace_clubs = make_card("A")
    two = make_card("2")
    ace_spades = make_card("A", CardSuit.SPADES)
    hand = Hand("Player", [ace_clubs, two, ace_spades])

    assert hand.remove_card_by_rank(CardRank("A")) is ace_spades
    assert hand.cards == [ace_clubs, two]
    assert hand.remove_card_by_rank(CardRank("K")) is None
    assert hand.cards == [ace_clubs, two]


def test_see_books_finds_complete_rank_sets_without_mutating_hand() -> None:
    book = make_book("Q")
    kicker = make_card("2")
    hand = Hand("Player", [*book, kicker])

    assert hand.see_books_in_hand() == [book]
    assert hand.cards == [*book, kicker]
    assert len(hand.book_pile) == 0


def test_make_book_removes_cards_and_records_book() -> None:
    book = make_book("K")
    hand = Hand("Player", [*book, make_card("3")])

    hand.make_book(book)

    assert [card.rank.value for card in hand.cards] == ["3"]
    assert hand.book_pile.books == [book]
    assert len(hand.book_pile) == 1


def test_make_book_rejects_cards_not_in_hand() -> None:
    hand = Hand("Player", [make_card("4")])

    with pytest.raises(ValueError, match="not in your hand"):
        hand.make_book(make_book("4"))

    assert len(hand.book_pile) == 0


def test_hand_sort_orders_cards_by_rank() -> None:
    king = make_card("K")
    ace = make_card("A")
    ten = make_card("10")
    two = make_card("2")
    hand = Hand("Player", [king, ace, ten, two])

    hand.sort()

    assert hand.cards == [ace, two, ten, king]
