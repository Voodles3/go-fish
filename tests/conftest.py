import pytest

from src.config import GameConfig
from src.engine import GameEngine, GameState


@pytest.fixture
def engine() -> GameEngine:
    return GameEngine(GameConfig(starting_cards=3, computer_name="Ada", dev_mode=True))


@pytest.fixture
def active_engine(engine: GameEngine) -> GameEngine:
    engine.reset(GameState.PLAYER_TURN)
    return engine
