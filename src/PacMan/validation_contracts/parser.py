"""This module provides data processing and validation functionalities
for configuration files."""

import re
import json
import logging
from typing import Any
from pydantic import ValidationError
from src.PacMan.validation_contracts.valid_game_config import (
                                    ValidAppEntriesConfig,
                                    ValidBoardConfig)

logger = logging.getLogger(__name__)


# TODO work on error handling
class DataProcessor:
    """Class to process and validate application configuration data."""
    @staticmethod
    def load_dataset(valid_path: str) -> dict[str, Any]:
        """
        Loads and cleans a JSON configuration dataset.

        Args:
            valid_path: The path to the JSON configuration file.

        Returns:
            The loaded configuration dictionary.

        Raises:
            SystemExit: If loading or parsing fails.
        """
        try:
            with open(valid_path, "r", encoding="utf-8") as f:
                # raw_data: dict[str, Any] = json.load(f)
                text: str = f.read()
                # regex: Look for JSONS, not for comments!
                # group 1 non-capturing group for double-quoted JSON
                #         strings - loops from (") to next valid (")
                #         to extract the main content
                # group 2 for python and C/C++ comments
                # group 3 for multiline comments
                pattern = re.compile(
                    r'("(?:\\.|[^"\\])*")|(?:#|//)[^\n]*|/\*[\s\S]*?\*/')
                # this extract group 1 and if other group (2 or 3),
                #         sub by empty string
                cleaned = pattern.sub(lambda m: m.group(1) or "", text)
                raw_data = json.loads(cleaned)
            if raw_data is None:
                raise FileNotFoundError(
                    f"Config file contains null data: {valid_path}"
                )
            if not isinstance(raw_data, dict):
                raise ValueError(
                    "Invalid configuration format: expected a dictionary at"
                    f"{valid_path}"
                )
            return raw_data
        except (json.JSONDecodeError, KeyError):
            logger.critical("FATAL: unable to load config json.")
            raise SystemExit(1)
        except Exception:
            logger.critical("FATAL: unknown error when trying to"
                            "load config json.")
            raise SystemExit(1)

    @classmethod
    def resolve_and_validate(cls, **kwargs: Any) -> ValidAppEntriesConfig:
        """
        Resolves and validates configuration parameters into a validated model.

        Args:
            **kwargs: Configuration parameters.

        Returns:
            The validated application configuration.

        Raises:
            ValidationError: If configuration validation fails.
            Exception: If an unexpected error occurs.
        """
        payload: dict[str, Any] = {}
        # Discover all submodels and their fields.
        submodels: dict[str, Any] = {}
        for model_name, field_info in ValidAppEntriesConfig.\
                model_fields.items():
            sub_model = field_info.annotation
            if sub_model is not None and hasattr(sub_model, "model_fields"):
                submodels[model_name] = sub_model.model_fields
        # Count how many submodels contain each field.
        field_occurrences: dict[str, int] = {}
        for fields in submodels.values():
            for field_name in fields:
                field_occurrences[field_name] = (
                    field_occurrences.get(field_name, 0) + 1
                )
        # Resolve each submodel.
        for model_name, fields in submodels.items():
            submodel_payload = {}
            for field_name in fields:
                if field_occurrences[field_name] > 1:
                    # Ambiguous: identity is required.
                    input_name = f"{model_name.upper()}_{field_name.upper()}"
                else:
                    # Unique: generic name.
                    input_name = field_name
                val = kwargs.get(input_name)
                if val is not None:
                    submodel_payload[field_name] = val
            if submodel_payload:
                payload[model_name] = submodel_payload
        try:
            return ValidAppEntriesConfig(**payload)
        except (KeyError, ValidationError) as exc:
            logger.error(
                "DataProcessor.resolve_and_validate() failed: "
                "Configuration validation failed: %s", exc)
            board_dict: dict[str, Any]
            board = ValidBoardConfig(**payload[model_name]).model_dump()
            board_dict = {"board": board}
            return ValidAppEntriesConfig(**board_dict)
        except Exception as err:
            logger.error(err)
            raise
