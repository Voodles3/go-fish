# Go Fish

A command-line Go Fish game where you play one-on-one against a computer opponent.

## Features

- Player vs. computer Go Fish with a standard 52-card deck.
- Randomized first player and shuffled deal.
- Turn-by-turn CLI prompts for asking, drawing, status checks, and sorting.
- Automatic book detection and scoring.
- Automatic empty-hand handling.
- End-game scoring by completed books.
- Optional developer commands for inspecting and manipulating game state.

## Rules Implemented

- **Setup:** each player starts with the configured number of cards.
- **Asking:** on your turn, ask for a rank you already hold, such as `ask 7` or `ask A`.
- **Successful ask:** if the opponent has that rank, they give you all matching cards and you go again.
- **Go fish:** if the opponent does not have that rank, draw one card. Drawing the requested rank lets you go again; drawing any other rank passes the turn.
- **Books:** four cards of the same rank make a book. Books are moved out of the hand automatically and count as points.
- **Empty hand at turn start:** draw one card and continue the turn.
- **Empty hand after making a book:** if a card transfer or go-fish draw creates a book and empties that player's hand, they draw one card and the turn passes.
- **Empty deck:** if a player needs to draw but the deck is empty, they cannot draw and play continues when possible. If a player's hand and the deck are both empty, the game ends.
- **Winning:** the player with the most books wins.

- Computer turns follow the same rules as player turns.

## Commands

Always available:

- `new`: start a new game.
- `restart`: reset to the welcome screen.
- `help`: show available commands.
- `help <command>`: show usage for one command.
- `exit`: exit the program.

Available during a game:

- `ask <rank>`: ask the computer for a rank you hold.
- `status`: show your hand, card counts, and book counts.
- `sort`: sort your hand by rank.

Developer commands are available when dev mode is enabled:

- `see hand`: show the computer's hand.
- `see deck`: show the remaining deck.
- `draw`: draw one card into the player hand.
- `give [player | computer] <rank>`: move a card of the requested rank from the deck to a hand.
- `remove [player | computer] <rank>`: remove a card of the requested rank from a hand.

## Development

Requirements:

- Python 3.12+
- `uv`

Run the app:

```bash
uv run python -m src.main
```

Run tests:

```bash
uv run pytest
```

Run type checking:

```bash
uv run mypy src tests
```

Build a standalone executable:

```bash
uv run pyinstaller --onefile --name go-fish src/main.py
```
