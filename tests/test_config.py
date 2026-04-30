from typing import Any

import pytest
from pydantic import ValidationError

from src.config import GameConfig


def test_game_config_defaults_and_string_stripping() -> None:
    config = GameConfig(computer_name="  Ada  ")

    assert config.starting_cards == 7
    assert config.computer_name == "Ada"
    assert config.dev_mode is True


def test_game_config_validates_assignment() -> None:
    config = GameConfig()

    with pytest.raises(ValidationError):
        config.starting_cards = 0


@pytest.mark.parametrize(
    "kwargs",
    [
        {"starting_cards": 0},
        {"starting_cards": "7"},
        {"dev_mode": "true"},
        {"extra_option": True},
    ],
)
def test_game_config_rejects_invalid_values(
    kwargs: dict[str, Any],
) -> None:
    with pytest.raises(ValidationError):
        GameConfig(**kwargs)
