
# import pytest

# from pydantic import ValidationError

# from src.PacMan.validation_contracts.valid_game_config import (
#     ValidBoardConfig,
#     ValidAppEntriesConfig,
# )


# # =========================================================
# # 1. DEFAULT VALUES
# # =========================================================

# def test_board_config_applies_defaults():
#     result = ValidBoardConfig()

#     assert result.model_dump() == {
#         "cheat": False,
#         "nb_cells": 10,
#         "hub_panels_prop": 5,
#         "size": 500,
#         "lives": 3,
#         "bg_color": 0x000000,
#         "walls_color": 0x0101F2,
#         "pellet_color": 0xFFFFFF
#     }


# # =========================================================
# # 2. FIELD CONSTRAINTS
# # =========================================================

# @pytest.mark.parametrize(
#     "field, value",
#     [
#         ("nb_cells", 5),
#         ("nb_cells", 15),
#         ("hub_panels_prop", 1),
#         ("hub_panels_prop", 5),
#         ("size", 500),
#         ("size", 750),
#     ]
# )
# def test_board_config_accepts_valid_boundary_values(field, value):
#     result = ValidBoardConfig(**{field: value})

#     assert getattr(result, field) == value


# @pytest.mark.parametrize(
#     "field, value",
#     [
#         ("nb_cells", 4),
#         ("nb_cells", 30),
#         ("hub_panels_prop", -1),
#         ("hub_panels_prop", 6),
#         ("size", 499),
#         ("size", 751),
#     ]
# )
# def test_board_config_rejects_out_of_range_values(field, value):
#     with pytest.raises(ValidationError):
#         ValidBoardConfig(**{field: value})


# # =========================================================
# # 3. SUBCONFIGURATION ASSEMBLY
# # =========================================================

# def test_app_entries_assembles_board_from_top_level_fields():
#     result = ValidAppEntriesConfig(
#         board={
#             "cheat": True,
#             "nb_cells": 5,
#             "size": 600,
#             "hub_panels_prop": 3,
#             "lives": 3,
#             "bg_color": "0x000000",
#             "walls_color": "0x0101F2",
#             "pellet_color": "0xFFFFFF"
#         }
#     )

#     assert result.board.model_dump() == {
#         "cheat": True,
#         "nb_cells": 5,
#         "hub_panels_prop": 3,
#         "size": 600,
#         "lives": 3,
#         "bg_color": 0x000000,
#         "walls_color": 0x0101F2,
#         "pellet_color": 0xFFFFFF
#     }


# # =========================================================
# # 4. EXISTING BOARD CONFIGURATION
# # =========================================================

# def test_app_entries_preserves_explicit_board_configuration():
#     result = ValidAppEntriesConfig(
#         board={
#             "nb_cells": 12,
#             "hub_panels_prop": 2,
#             "lives": 3,
#             "bg_color": "0x000000",
#             "walls_color": "0x0101F2",
#             "pellet_color": "0xFFFFFF"
#         },
#         size=700,
#         cheat=True,
#     )

#     assert result.board.model_dump() == {
#         "cheat": False,
#         "nb_cells": 12,
#         "hub_panels_prop": 2,
#         "size": 500,
#         "lives": 3,
#         "bg_color": 0x000000,
#         "walls_color": 0x0101F2,
#         "pellet_color": 0xFFFFFF
#     }
