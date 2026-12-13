"""This module defines validation models for application configuration."""

import re
from pydantic import Field, BaseModel, model_validator, ValidationError
from typing import Any, cast


def is_valid_hex(value: str) -> bool:
    if not value or not isinstance(value, str):
        return False
    return bool(re.fullmatch(r"0x[0-9A-Fa-f]{6}", value))


class DefaultFallbackModel(BaseModel):
    def __init__(self, **data: dict[str, Any]) -> None:
        try:
            super().__init__(**data)
        except ValidationError as e:
            # Find fields that failed validation
            invalid_fields = {
                error["loc"][0]
                for error in e.errors()
                if (error["loc"] and error["loc"][0]
                    in self.__class__.model_fields)
            }
            print(invalid_fields)
            # Replace invalid fields with their defaults
            for name in invalid_fields:
                field = self.__class__.model_fields[cast(str, name)]
                if field.is_required():
                    continue
                data[cast(str, name)] = field.get_default(
                    call_default_factory=True)
            # Retry validation
            super().__init__(**data)


class ValidBoardConfig(DefaultFallbackModel):
    """Validation model for game board configuration."""
    cheat: bool = Field(default=False)
    hub_panels_prop: int = Field(default=5, gt=0, le=5)
    size: int = Field(default=500, ge=500, le=750)
    nb_cells: int = Field(default=10, ge=5, le=15)
    lives: int = Field(default=3, ge=0, le=10)
    bg_color: int = Field(default=0x000000, ge=0x000000, le=0xFFFFFF)
    walls_color: int = Field(default=0x0101F2, ge=0x000000, le=0xFFFFFF)
    pellet_color: int = Field(default=0xFFFFFF, ge=0x000000, le=0xFFFFFF)


class ValidAppEntriesConfig(BaseModel):
    """Main validation model for application configuration."""
    board: ValidBoardConfig

    @model_validator(mode='before')
    @classmethod
    def assemble_sub_configs(cls,
                             data: dict[str, Any]
                             ) -> dict[str, Any]:
        """
        Assembles and converts sub-configurations before validation.

        Args:
            data: The raw configuration data.

        Returns:
            The assembled configuration dictionary.
        """
        if "board" not in data:
            data["board"] = {
                "cheat": data.get("cheat"),
                "size": data.get("size"),
                "hub_panels_prop": data.get("hub_panels_prop"),
                "lives": data.get("lives"),
                "nb_cells": data.get("nb_cells"),
                "pellet_color": data.get("pellet_color"),
                "bg_color": data.get("bg_color"),
                "walls_color": data.get("walls_color")
            }
        data["board"]["walls_color"] = (
            int(data["board"]["walls_color"], 16)
            if is_valid_hex(data["board"]["walls_color"])
            else data["board"]["walls_color"])
        data["board"]["pellet_color"] = (
            int(data["board"]["pellet_color"], 16)
            if is_valid_hex(data["board"]["pellet_color"])
            else data["board"]["pellet_color"])
        data["board"]["bg_color"] = (
            int(data["board"]["bg_color"], 16)
            if is_valid_hex(data["board"]["bg_color"])
            else data["board"]["bg_color"])
        return data
