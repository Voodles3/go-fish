# --- GAME ---

WELCOME_MSG = """
Welcome to Go Fish!
- To start a new game, type 'new'
- For help with commands, type 'help'
- To exit the program, type 'exit'
- To restart the program, type 'restart'
Enjoy!
"""


STATUS_MSG = """- You have {num_player_cards} {player_card_word}: {player_hand}
- You have {num_player_books} {player_book_word}

- {computer_name} has {num_computer_cards} {computer_card_word}
- {computer_name} has {num_computer_books} {computer_book_word}

It's your turn."""


NEW_GAME_MSG = """The cards have been shuffled!
You and {computer_name} have been dealt {cards} cards each.
{starting_player} will go first!
"""


PLAYER_TURN_MSG = """You're up!
"""

COMPUTER_TURN_MSG = """{computer_name} is up!
"""

COMPUTER_GOT_CARDS_MSG = """{computer_name} got {n} {card_name}{card_plural} from you and gets to go again!
"""

PLAYER_GOT_CARDS_MSG = """You got {n} {card_name}{card_plural} from {computer_name} and get to go again!
"""

PLAYER_HAS_BOOK_MSG = """{heading}
- Your hand: {hand}
- Your book is: {book}
- You now have a total of {num_books} {book_word}!
"""

COMPUTER_HAS_BOOK_MSG = """{heading}
- {computer_name}'s book is: {book}
- {computer_name} now has a total of {num_books} {book_word}!
"""

PLAYER_ASK_FOR_CARD_MSG = """You:
  Hey {computer_name}, got any {card_name}{card_plural}?"""

COMPUTER_ASK_FOR_CARD_MSG = """{computer_name}:
  Hey, you got any {card_name}{card_plural}?"""


GIVE_CARDS_MSG = """{opponent}:
  Yeah... Here you go."""


GO_FISH_MSG = """{opponent}:
  Nope! Go fish!
{player}:
  Aw man...
"""

PLAYER_DRAW_CARD_MSG = """You drew {article} {card}
"""
COMPUTER_DRAW_CARD_MSG = """{computer_name} drew a card
"""

PLAYER_HAND_EMPTY_MSG = """Your hand is empty
You draw a card"""

COMPUTER_HAND_EMPTY_MSG = """{computer_name}'s hand is empty
{computer_name} draws a card"""

PLAYER_DREW_REQUESTED_CARD_MSG = """You drew the rank you asked for!
You get to go again.
"""

COMPUTER_DREW_REQUESTED_CARD_MSG = """{computer_name} drew the rank they asked for!
{computer_name} gets to go again.
"""

CONFIRMATION_MSG = "Are you sure? (y/n) "

INVALID_RANK_MSG = """Invalid card rank: '{rank}'
The valid ranks are: ['a', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'j', 'q', 'k']"""

UNOWNED_RANK_MSG = """You don't have {article} {card_name}!
- You currently have {num_cards} cards: {cards}
Tip: type 'status' to view the full turn status"""


# --- COMMANDS ---

HELP_MSG = """--- Here are the commands you can use. ---

Always available commands:
- `new`: starts a new game
- `exit`: exits the program
- `restart`: restarts the program
- `help [command]`: display this message, or display usage of a command

Game commands (only available while in a game):
- `ask <rank>`: ask opponent for a card of a specific rank
    e.g. `7`, `10`, `a`, `j`
- `status`: display the status of the turn and see your cards
"""

UNKNOWN_COMMAND_MSG = """Unknown command: '{command}'
Type 'help' to view all commands
"""

UNAVAILABLE_COMMAND_MSG = """Unavailable command: '{command}'
You can't use this command right now!
Type 'help' to view all commands
"""

INVALID_ARGS_MSG = """Invalid arguments
Correct usage: {usage}
Type 'help' to view correct usage of all commands
"""

USAGE_MSG = """Name: {name}
Description: {description}
Usage: {usage}
"""

# --- DEV ---

CARD_NOT_IN_DECK_MSG = """That card isn't in the deck!"""
CARD_NOT_IN_HAND_MSG = """That card isn't in the hand!"""


# --- FORMATTING ---

CURSOR = "<GoFish> "
SEPARATOR = "======================================================="
