import pytest

from src.assets import CardSuit, Deck, Hand
from src.engine import GameEngine, GameState
from src.prompts import WELCOME_MSG

from .helpers import make_book, make_card, set_deck


def test_engine_initializes_inactive_with_fresh_game_objects(
    engine: GameEngine,
) -> None:
    assert engine.game_state is GameState.INACTIVE
    assert len(engine.deck) == 52
    assert len(engine.player_hand) == 0
    assert len(engine.computer_hand) == 0


def test_reset_replaces_game_objects_and_sets_requested_state(
    engine: GameEngine,
) -> None:
    old_deck = engine.deck
    engine.player_hand.add([make_card("A")])

    engine.reset(GameState.PLAYER_TURN)

    assert engine.game_state is GameState.PLAYER_TURN
    assert engine.deck is not old_deck
    assert len(engine.deck) == 52
    assert len(engine.player_hand) == 0
    assert len(engine.computer_hand) == 0


def test_start_game_shuffles_deals_and_enters_player_turn(
    monkeypatch: pytest.MonkeyPatch,
    engine: GameEngine,
    capsys: pytest.CaptureFixture[str],
) -> None:
    player_turn_calls = 0

    def fake_player_turn() -> None:
        nonlocal player_turn_calls
        player_turn_calls += 1

    monkeypatch.setattr("src.assets.random.shuffle", lambda cards: None)
    monkeypatch.setattr("src.engine.random.randrange", lambda stop: 0)
    monkeypatch.setattr(engine, "player_turn", fake_player_turn)

    engine.start_game()

    assert engine.game_state is GameState.PLAYER_TURN
    assert len(engine.player_hand) == engine.config.starting_cards
    assert len(engine.computer_hand) == engine.config.starting_cards
    assert len(engine.deck) == 52 - (engine.config.starting_cards * 2)
    assert player_turn_calls == 1
    output = capsys.readouterr().out
    assert "The cards have been shuffled!" in output
    assert "You will go first!" in output


def test_restart_resets_to_inactive_and_prints_welcome(
    engine: GameEngine, capsys: pytest.CaptureFixture[str]
) -> None:
    engine.reset(GameState.PLAYER_TURN)

    engine.restart()

    assert engine.game_state is GameState.INACTIVE
    assert capsys.readouterr().out == WELCOME_MSG + "\n"


def test_player_turn_checks_books_then_displays_status(
    monkeypatch: pytest.MonkeyPatch, engine: GameEngine
) -> None:
    calls: list[str] = []
    monkeypatch.setattr(
        engine, "handle_book_in_hand", lambda hand: calls.append("books")
    )

    def fake_handle_hand_empty(hand: Hand) -> bool:
        calls.append(hand.owner)
        return False

    monkeypatch.setattr(engine, "handle_hand_empty", fake_handle_hand_empty)
    monkeypatch.setattr(engine, "display_status", lambda: calls.append("status"))

    engine.player_turn()

    assert calls == ["books", "Player", "status"]


def test_computer_turn_checks_books_and_empty_hand_then_asks(
    monkeypatch: pytest.MonkeyPatch, engine: GameEngine
) -> None:
    calls: list[str] = []
    monkeypatch.setattr(
        engine, "handle_book_in_hand", lambda hand: calls.append("books")
    )

    def fake_handle_hand_empty(hand: Hand) -> bool:
        calls.append(hand.owner)
        return False

    monkeypatch.setattr(engine, "handle_hand_empty", fake_handle_hand_empty)
    monkeypatch.setattr(engine, "computer_ask_for_card", lambda: calls.append("ask"))

    engine.computer_turn()

    assert calls == ["books", "Computer", "ask"]


def test_card_rank_owned_normalizes_rank(engine: GameEngine) -> None:
    hand = Hand("Player", [make_card("A")])

    assert engine.card_rank_owned(hand, " a ")
    assert not engine.card_rank_owned(hand, "K")


def test_sort_hand_sorts_player_cards_and_prints_status(
    active_engine: GameEngine, capsys: pytest.CaptureFixture[str]
) -> None:
    active_engine.player_hand = Hand(
        "Player", [make_card("K"), make_card("A"), make_card("10")]
    )

    active_engine.sort_hand()

    assert [card.rank.value for card in active_engine.player_hand] == ["A", "10", "K"]
    assert "Your cards have been sorted:" in capsys.readouterr().out


def test_draw_card_adds_top_deck_card_to_hand_and_prints_article(
    active_engine: GameEngine, capsys: pytest.CaptureFixture[str]
) -> None:
    ace = make_card("A")
    set_deck(active_engine, [make_card("2"), ace])

    drawn = active_engine.draw_card(active_engine.player_hand)

    assert drawn is ace
    assert active_engine.player_hand.cards == [ace]
    assert "You drew an" in capsys.readouterr().out


def test_check_for_player_books_returns_false_when_none_exist(
    active_engine: GameEngine, capsys: pytest.CaptureFixture[str]
) -> None:
    active_engine.player_hand = Hand("Player", [make_card("A"), make_card("2")])

    active_engine.handle_book_in_hand(active_engine.player_hand)

    assert capsys.readouterr().out == ""


def test_check_for_player_books_moves_one_book_to_book_pile(
    active_engine: GameEngine, capsys: pytest.CaptureFixture[str]
) -> None:
    book = make_book("8")
    active_engine.player_hand = Hand("Player", [*book, make_card("2")])

    active_engine.handle_book_in_hand(active_engine.player_hand)

    assert [card.rank.value for card in active_engine.player_hand.cards] == ["2"]
    assert active_engine.player_hand.book_pile.books == [book]
    output = capsys.readouterr().out
    assert "You have a book!" in output
    assert "You now have a total of 1 book!" in output


def test_check_for_player_books_after_draw_mentions_drawn_card(
    active_engine: GameEngine, capsys: pytest.CaptureFixture[str]
) -> None:
    book = make_book("5")
    drawn = book[-1]
    active_engine.player_hand = Hand("Player", [*book])

    active_engine.handle_book_in_hand(
        active_engine.player_hand, after_draw=True, drawn_card=drawn
    )

    assert f"Drawing the {drawn} gave you a book!" in capsys.readouterr().out


def test_player_has_book_in_hand_rejects_multiple_books(
    active_engine: GameEngine,
) -> None:
    active_engine.player_hand = Hand("Player", [*make_book("3"), *make_book("4")])

    with pytest.raises(ValueError, match="multiple books"):
        active_engine.has_book_in_hand(active_engine.player_hand)


def test_handle_player_hand_empty_returns_whether_it_drew_a_card(
    active_engine: GameEngine,
) -> None:
    ace = make_card("A")
    king = make_card("K")
    active_engine.player_hand = Hand("Player", [ace])
    set_deck(active_engine, [king])

    assert active_engine.handle_hand_empty(active_engine.player_hand) is False
    assert active_engine.player_hand.cards == [ace]
    assert active_engine.deck.cards == [king]

    active_engine.player_hand = Hand("Player")

    assert active_engine.handle_hand_empty(active_engine.player_hand) is True
    assert active_engine.player_hand.cards == [king]
    assert active_engine.deck.cards == []


def test_player_turn_makes_book_refills_empty_player_hand_then_allows_play(
    active_engine: GameEngine,
) -> None:
    book = make_book("9")
    replacement = make_card("K")
    blocker = make_card("2")
    active_engine.player_hand = Hand("Player", [*book])
    active_engine.computer_hand = Hand("Computer", [blocker])
    set_deck(active_engine, [replacement])

    active_engine.player_turn()

    assert active_engine.player_hand.book_pile.books == [book]
    assert active_engine.player_hand.cards == [replacement]
    assert active_engine.computer_hand.cards == [blocker]
    assert active_engine.deck.cards == []


def test_go_fish_requested_card_makes_book_then_refills_empty_hand(
    monkeypatch: pytest.MonkeyPatch,
    active_engine: GameEngine,
) -> None:
    book = make_book("A")
    replacement = make_card("K")
    active_engine.player_hand = Hand("Player", list(book[:3]))
    active_engine.computer_hand = Hand("Computer", [make_card("2")])
    set_deck(active_engine, [replacement, book[3]])
    player_turn_calls = 0

    def fake_player_turn() -> None:
        nonlocal player_turn_calls
        player_turn_calls += 1

    monkeypatch.setattr(active_engine, "player_turn", fake_player_turn)

    active_engine.player_ask_for_card("A")

    assert player_turn_calls == 1
    assert active_engine.player_hand.book_pile.books == [book]
    assert active_engine.player_hand.cards == [replacement]
    assert active_engine.deck.cards == []


def test_opponent_card_makes_book_then_refills_empty_hand(
    active_engine: GameEngine,
) -> None:
    book = make_book("8")
    replacement = make_card("K")
    active_engine.player_hand = Hand("Player", list(book[:3]))
    active_engine.computer_hand = Hand("Computer", [book[3]])
    set_deck(active_engine, [replacement])

    active_engine.player_ask_for_card("8")

    assert active_engine.player_hand.book_pile.books == [book]
    assert active_engine.player_hand.cards == [replacement]
    assert active_engine.computer_hand.cards == []
    assert active_engine.deck.cards == []


def test_opponent_card_makes_book_without_refill_when_hand_still_has_cards(
    active_engine: GameEngine,
) -> None:
    book = make_book("J")
    kicker = make_card("2")
    replacement = make_card("K")
    active_engine.player_hand = Hand("Player", [*book[:3], kicker])
    active_engine.computer_hand = Hand("Computer", [book[3]])
    set_deck(active_engine, [replacement])

    active_engine.player_ask_for_card("J")

    assert active_engine.player_hand.book_pile.books == [book]
    assert active_engine.player_hand.cards == [kicker]
    assert active_engine.computer_hand.cards == []
    assert active_engine.deck.cards == [replacement]


def test_player_ask_for_card_rejects_invalid_rank(
    active_engine: GameEngine, capsys: pytest.CaptureFixture[str]
) -> None:
    active_engine.player_ask_for_card("joker")

    assert "Invalid card rank: 'joker'" in capsys.readouterr().out


def test_player_ask_for_card_rejects_rank_not_in_player_hand(
    active_engine: GameEngine, capsys: pytest.CaptureFixture[str]
) -> None:
    active_engine.player_hand = Hand("Player", [make_card("2")])

    active_engine.player_ask_for_card("A")

    output = capsys.readouterr().out
    assert "You don't have an ace!" in output
    assert "You currently have 1 cards" in output


def test_player_ask_for_card_takes_all_matching_cards_from_computer(
    monkeypatch: pytest.MonkeyPatch,
    active_engine: GameEngine,
    capsys: pytest.CaptureFixture[str],
) -> None:
    player_turn_calls = 0

    def fake_player_turn() -> None:
        nonlocal player_turn_calls
        player_turn_calls += 1

    six_clubs = make_card("6")
    six_diamonds = make_card("6", CardSuit.DIAMONDS)
    active_engine.player_hand = Hand("Player", [six_clubs])
    active_engine.computer_hand = Hand(
        "Computer", [six_diamonds, make_card("6", CardSuit.HEARTS)]
    )
    monkeypatch.setattr(active_engine, "player_turn", fake_player_turn)

    active_engine.player_ask_for_card("6")

    assert len(active_engine.computer_hand) == 0
    assert len(active_engine.player_hand.get_cards_of_rank("6", view_only=True)) == 3
    assert player_turn_calls == 1
    output = capsys.readouterr().out
    assert "got any sixes" in output
    assert "You got 2 sixes from Ada" in output


def test_player_ask_for_card_go_fish_draws_requested_rank_and_keeps_turn(
    monkeypatch: pytest.MonkeyPatch,
    active_engine: GameEngine,
    capsys: pytest.CaptureFixture[str],
) -> None:
    player_turn_calls = 0
    active_engine.player_hand = Hand("Player", [make_card("A")])
    active_engine.computer_hand = Hand("Computer", [make_card("2")])
    set_deck(active_engine, [make_card("K"), make_card("A", CardSuit.SPADES)])
    monkeypatch.setattr(
        active_engine, "handle_book_in_hand", lambda *args, **kwargs: None
    )

    def fake_player_turn() -> None:
        nonlocal player_turn_calls
        player_turn_calls += 1

    monkeypatch.setattr(active_engine, "player_turn", fake_player_turn)

    active_engine.player_ask_for_card("A")

    assert player_turn_calls == 1
    assert active_engine.player_hand.cards[-1].rank.value == "A"
    output = capsys.readouterr().out
    assert "Go fish!" in output
    assert "You drew the rank you asked for!" in output


def test_player_ask_for_card_go_fish_wrong_rank_passes_to_computer(
    monkeypatch: pytest.MonkeyPatch,
    active_engine: GameEngine,
    capsys: pytest.CaptureFixture[str],
) -> None:
    computer_turn_calls = 0
    active_engine.player_hand = Hand("Player", [make_card("A")])
    active_engine.computer_hand = Hand("Computer", [make_card("2")])
    set_deck(active_engine, [make_card("K")])

    def fake_computer_turn() -> None:
        nonlocal computer_turn_calls
        computer_turn_calls += 1

    monkeypatch.setattr(active_engine, "computer_turn", fake_computer_turn)

    active_engine.player_ask_for_card("A")

    assert computer_turn_calls == 1
    assert active_engine.player_hand.cards[-1].rank.value == "K"
    output = capsys.readouterr().out
    assert "Go fish!" in output
    assert "You drew a" in output


def test_give_card_from_deck_adds_requested_card_to_hand(
    active_engine: GameEngine,
) -> None:
    ace = make_card("A")
    king = make_card("K")
    set_deck(active_engine, [ace, king])

    active_engine.give_card_from_deck(active_engine.player_hand, " a ")

    assert active_engine.player_hand.cards == [ace]
    assert active_engine.deck.cards == [king]


def test_give_card_from_deck_leaves_state_when_rank_invalid_or_missing(
    active_engine: GameEngine,
) -> None:
    king = make_card("K")
    set_deck(active_engine, [king])

    active_engine.give_card_from_deck(active_engine.player_hand, "joker")
    active_engine.give_card_from_deck(active_engine.player_hand, "A")

    assert active_engine.player_hand.cards == []
    assert active_engine.deck.cards == [king]


def test_remove_card_from_hand_removes_requested_card(
    active_engine: GameEngine,
) -> None:
    ace = make_card("A")
    king = make_card("K")
    active_engine.player_hand = Hand("Player", [ace, king])

    active_engine.remove_card_from_hand(active_engine.player_hand, " a ")

    assert active_engine.player_hand.cards == [king]


def test_remove_card_from_hand_leaves_state_when_rank_invalid_or_missing(
    active_engine: GameEngine,
) -> None:
    king = make_card("K")
    active_engine.player_hand = Hand("Player", [king])

    active_engine.remove_card_from_hand(active_engine.player_hand, "joker")
    active_engine.remove_card_from_hand(active_engine.player_hand, "A")

    assert active_engine.player_hand.cards == [king]


def test_display_status_uses_singular_and_plural_words(
    active_engine: GameEngine, capsys: pytest.CaptureFixture[str]
) -> None:
    active_engine.player_hand = Hand("Player", [make_card("A")])
    active_engine.player_hand.book_pile.add_book(make_book("2"))
    active_engine.computer_hand = Hand("Computer", [make_card("3"), make_card("4")])

    active_engine.display_status()

    output = capsys.readouterr().out
    assert "- You have 1 card:" in output
    assert "- You have 1 book" in output
    assert "- Ada has 2 cards" in output
    assert "- Ada has 0 books" in output


def test_dev_views_print_computer_hand_and_deck(
    active_engine: GameEngine, capsys: pytest.CaptureFixture[str]
) -> None:
    active_engine.computer_hand = Hand("Computer", [make_card("Q")])
    active_engine.deck = Deck([make_card("K")])

    active_engine.see_computer_hand()
    active_engine.see_deck()

    output = capsys.readouterr().out
    assert "[DEV] Bot hand:" in output
    assert "[DEV] Deck:" in output
