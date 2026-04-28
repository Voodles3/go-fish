from src.engine import GameEngine, handle_user_input
from src.prompts import WELCOME_MESSAGE


def main():
    print(WELCOME_MESSAGE)
    engine = GameEngine()
    handle_user_input(engine)


if __name__ == "__main__":
    main()
