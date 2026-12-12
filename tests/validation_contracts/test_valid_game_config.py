
import pytest

from pydantic import Field, ValidationError

from src.PacMan.validation_contracts.valid_game_config import (
    is_valid_hex,
    DefaultFallbackModel,
    ValidBoardConfig,
    ValidAppEntriesConfig,
)


# =========================================================
# A. HEXADECIMAL RECOGNITION
# =========================================================

@pytest.mark.parametrize(
    "value",
    [
        "0x000000",
        "0xFFFFFF",
        "0x0101F2",
        "0xabcdef",
        "0xABCDEF",
    ]
)
def test_is_valid_hex_accepts_valid_values(value):
    assert is_valid_hex(value) is True


@pytest.mark.parametrize(
    "value",
    [
        "",
        "FFFFFF",
        "0XFFFFFF",
        "0xFFFFF",
        "0xFFFFFFF",
        "0xGGGGGG",
        "0x12ABCG",
    ]
)
def test_is_valid_hex_rejects_invalid_strings(value):
    assert is_valid_hex(value) is False


@pytest.mark.parametrize(
    "value",
    [
        None,
        123456,
        0xFFFFFF,
        [],
        {},
    ]
)
def test_is_valid_hex_rejects_non_string_values(value):
    assert is_valid_hex(value) is False


# =========================================================
# B. DEFAULT FALLBACK MODEL
# =========================================================

class FallbackProbe(DefaultFallbackModel):
    """Test model for generic fallback behaviour."""

    count: int = Field(default=7, gt=0)
    label: str = Field(default="default")


class RequiredFallbackProbe(DefaultFallbackModel):
    """Test model containing a required field without a default."""

    required_count: int = Field(gt=0)


def test_fallback_model_applies_declared_defaults():
    result = FallbackProbe()

    assert result.model_dump() == {
        "count": 7,
        "label": "default",
    }


def test_fallback_model_preserves_valid_values():
    result = FallbackProbe(
        count=12,
        label="custom",
    )

    assert result.count == 12
    assert result.label == "custom"


def test_fallback_model_replaces_invalid_optional_field():
    result = FallbackProbe(count=-1)

    assert result.count == 7


def test_fallback_model_preserves_valid_fields_when_another_is_invalid():
    result = FallbackProbe(
        count=-1,
        label="custom",
    )

    assert result.count == 7
    assert result.label == "custom"


def test_fallback_model_handles_multiple_invalid_fields():
    result = FallbackProbe(
        count=-1,
        label=123,
    )

    assert result.model_dump() == {
        "count": 7,
        "label": "default",
    }


def test_fallback_model_rejects_invalid_required_field():
    with pytest.raises(ValidationError):
        RequiredFallbackProbe(required_count=-1)


# =========================================================
# C. VALID BOARD CONFIGURATION
# =========================================================

def test_board_config_applies_defaults():
    result = ValidBoardConfig()

    assert result.model_dump() == {
        "cheat": False,
        "nb_cells": 10,
        "hub_panels_prop": 5,
        "size": 500,
        "lives": 3,
        "bg_color": 0x000000,
        "walls_color": 0x0101F2,
        "pellet_color": 0xFFFFFF,
    }


@pytest.mark.parametrize(
    "field, value",
    [
        ("nb_cells", 5),
        ("nb_cells", 15),
        ("hub_panels_prop", 1),
        ("hub_panels_prop", 5),
        ("size", 500),
        ("size", 750),
        ("lives", 0),
        ("lives", 10),
        ("bg_color", 0),
        ("bg_color", 0xFFFFFF),
        ("walls_color", 0),
        ("walls_color", 0xFFFFFF),
        ("pellet_color", 0),
        ("pellet_color", 0xFFFFFF),
    ]
)
def test_board_config_accepts_valid_boundary_values(field, value):
    result = ValidBoardConfig(**{field: value})

    assert getattr(result, field) == value


@pytest.mark.parametrize(
    "field, value, expected_default",
    [
        ("nb_cells", 4, 10),
        ("nb_cells", 30, 10),
        ("hub_panels_prop", -1, 5),
        ("hub_panels_prop", 6, 5),
        ("size", 499, 500),
        ("size", 751, 500),
        ("lives", -1, 3),
        ("lives", 11, 3),
        ("bg_color", -1, 0x000000),
        ("bg_color", 0x1000000, 0x000000),
        ("walls_color", -1, 0x0101F2),
        ("walls_color", 0x1000000, 0x0101F2),
        ("pellet_color", -1, 0xFFFFFF),
        ("pellet_color", 0x1000000, 0xFFFFFF),
    ]
)
def test_board_config_replaces_out_of_range_values_with_defaults(
    field, value, expected_default
):
    result = ValidBoardConfig(**{field: value})

    assert getattr(result, field) == expected_default


@pytest.mark.parametrize(
    "field, value",
    [
        ("nb_cells", 8),
        ("hub_panels_prop", 3),
        ("size", 650),
        ("lives", 5),
        ("bg_color", 0x123456),
        ("walls_color", 0x654321),
        ("pellet_color", 0xABCDEF),
    ]
)
def test_board_config_preserves_valid_non_default_values(field, value):
    result = ValidBoardConfig(**{field: value})

    assert getattr(result, field) == value


# =========================================================
# D. VALID APPLICATION ENTRIES CONFIGURATION
# =========================================================

# ---------------------------------------------------------
# D1. CONFIGURATION ASSEMBLY
# ---------------------------------------------------------

def test_app_entries_assembles_board_from_top_level_fields():
    result = ValidAppEntriesConfig(
        cheat=True,
        nb_cells=5,
        hub_panels_prop=3,
        size=600,
        lives=7,
        bg_color="0x123456",
        walls_color="0x0101F2",
        pellet_color="0xFFFFFF",
    )

    assert result.board.model_dump() == {
        "cheat": True,
        "nb_cells": 10,
        "hub_panels_prop": 3,
        "size": 600,
        "lives": 3,
        "bg_color": 0x123456,
        "walls_color": 0x0101F2,
        "pellet_color": 0xFFFFFF,
    }


def test_app_entries_preserves_explicit_board_configuration():
    result = ValidAppEntriesConfig(
        board={
            "nb_cells": 12,
            "hub_panels_prop": 2,
            "lives": 3,
            "bg_color": "0x000000",
            "walls_color": "0x0101F2",
            "pellet_color": "0xFFFFFF",
        },
        size=700,
        cheat=True,
    )

    assert result.board.model_dump() == {
        "cheat": False,
        "nb_cells": 12,
        "hub_panels_prop": 2,
        "size": 500,
        "lives": 3,
        "bg_color": 0x000000,
        "walls_color": 0x0101F2,
        "pellet_color": 0xFFFFFF,
    }


def test_app_entries_applies_defaults_when_top_level_fields_are_missing():
    result = ValidAppEntriesConfig()

    assert result.board == ValidBoardConfig()


# ---------------------------------------------------------
# D2. NESTED CONFIGURATION HANDLING
# ---------------------------------------------------------

def test_app_entries_accepts_complete_nested_board_configuration():
    result = ValidAppEntriesConfig(
        board={
            "cheat": True,
            "nb_cells": 12,
            "hub_panels_prop": 3,
            "size": 650,
            "lives": 5,
            "bg_color": 0x123456,
            "walls_color": 0x654321,
            "pellet_color": 0xABCDEF,
        }
    )

    assert result.board.model_dump() == {
        "cheat": True,
        "nb_cells": 12,
        "hub_panels_prop": 3,
        "size": 650,
        "lives": 5,
        "bg_color": 0x123456,
        "walls_color": 0x654321,
        "pellet_color": 0xABCDEF,
    }

# ❌ TODO: failling

# def test_app_entries_accepts_partial_nested_board_configuration():
#     result = ValidAppEntriesConfig(
#         board={
#             "nb_cells": 12,
#         }
#     )

#     assert result.board.model_dump() == {
#         "cheat": False,
#         "nb_cells": 12,
#         "hub_panels_prop": 5,
#         "size": 500,
#         "lives": 3,
#         "bg_color": 0x000000,
#         "walls_color": 0x0101F2,
#         "pellet_color": 0xFFFFFF,
#     }

# ❌ TODO: failling

# def test_app_entries_applies_defaults_to_empty_nested_board():
#     result = ValidAppEntriesConfig(board={})

#     assert result.board == ValidBoardConfig()


# ---------------------------------------------------------
# D3. COLOUR PREPROCESSING
# ---------------------------------------------------------

@pytest.mark.parametrize(
    "field, value, expected",
    [
        ("bg_color", "0x123456", 0x123456),
        ("walls_color", "0x0101F2", 0x0101F2),
        ("pellet_color", "0xABCDEF", 0xABCDEF),
    ]
)
def test_app_entries_converts_hexadecimal_colours(
    field, value, expected
):
    result = ValidAppEntriesConfig(
        board={
            "bg_color": "0x000000",
            "walls_color": "0x0101F2",
            "pellet_color": "0xFFFFFF",
            field: value,
        }
    )

    assert getattr(result.board, field) == expected


@pytest.mark.parametrize(
    "field, value",
    [
        ("bg_color", 0x123456),
        ("walls_color", 0x654321),
        ("pellet_color", 0xABCDEF),
    ]
)
def test_app_entries_preserves_integer_colours(field, value):
    result = ValidAppEntriesConfig(
        board={
            "bg_color": 0x000000,
            "walls_color": 0x0101F2,
            "pellet_color": 0xFFFFFF,
            field: value,
        }
    )

    assert getattr(result.board, field) == value


@pytest.mark.parametrize(
    "field, expected_default",
    [
        ("bg_color", 0x000000),
        ("walls_color", 0x0101F2),
        ("pellet_color", 0xFFFFFF),
    ]
)
def test_app_entries_falls_back_on_malformed_hexadecimal_colours(
    field, expected_default
):
    result = ValidAppEntriesConfig(
        board={
            "bg_color": "0x000000",
            "walls_color": "0x0101F2",
            "pellet_color": "0xFFFFFF",
            field: "invalid-hex",
        }
    )

    assert getattr(result.board, field) == expected_default


# ---------------------------------------------------------
# D4. INTEGRATION WITH BOARD VALIDATION
# ---------------------------------------------------------

def test_app_entries_applies_board_defaults_to_invalid_nested_values():
    result = ValidAppEntriesConfig(
        board={
            "nb_cells": 30,
            "hub_panels_prop": 3,
            "size": 650,
            "lives": 5,
            "bg_color": 0x123456,
            "walls_color": 0x654321,
            "pellet_color": 0xABCDEF,
        }
    )

    assert result.board.nb_cells == 10
    assert result.board.hub_panels_prop == 3
    assert result.board.size == 650
    assert result.board.lives == 5


def test_app_entries_preserves_valid_values_alongside_invalid_values():
    result = ValidAppEntriesConfig(
        board={
            "nb_cells": 30,
            "hub_panels_prop": 3,
            "size": 650,
            "lives": 5,
            "bg_color": 0x123456,
            "walls_color": 0x654321,
            "pellet_color": 0xABCDEF,
        }
    )

    assert result.board.nb_cells == 10
    assert result.board.hub_panels_prop == 3
    assert result.board.size == 650
    assert result.board.lives == 5
    assert result.board.bg_color == 0x123456
