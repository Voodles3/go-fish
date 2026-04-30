from src.config import GameConfig
from src.engine import GameEngine
from src.input import handle_user_input
from src.prompts import WELCOME_MSG


def main() -> None:
    print(WELCOME_MSG)
    config = GameConfig()
    engine = GameEngine(config)

    handle_user_input(engine)


if __name__ == "__main__":
    main()
