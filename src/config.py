from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class GameConfig(BaseModel):
    model_config = ConfigDict(
        extra="forbid", strict=True, validate_assignment=True, str_strip_whitespace=True
    )

    starting_cards: Annotated[int, Field(ge=1)] = 3
    computer_name: str = "Bot"
    dev_mode: bool = True
