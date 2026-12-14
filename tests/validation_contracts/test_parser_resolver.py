import logging
from types import SimpleNamespace

import pytest
from pydantic import BaseModel, ValidationError, Field
from src.PacMan.validation_contracts.valid_game_config import DefaultFallbackModel
from src.PacMan.validation_contracts.parser import DataProcessor


# =========================================================
# FIXTURES AND SYNTHETIC MODELS
# =========================================================

class TestAppEntries(BaseModel):
    app_name: str
    version: str = "1.0"


class TestValidConfig(BaseModel):
    app_entries: TestAppEntries


@pytest.fixture
def config_model(monkeypatch):
    monkeypatch.setattr(
        "src.PacMan.validation_contracts.parser.ValidAppEntriesConfig",
        TestValidConfig
    )
    return TestValidConfig


class FakeFieldInfo:
    def __init__(self, annotation):
        self.annotation = annotation


class FakeSubmodel:
    model_fields = {
        "app_name": FakeFieldInfo(str),
        "version": FakeFieldInfo(str)
    }


class FakeConfig:
    model_fields = {
        "app_entries": FakeFieldInfo(FakeSubmodel)
    }

    def __init__(self, **kwargs):
        self.payload = kwargs


@pytest.fixture
def structural_config(monkeypatch):
    monkeypatch.setattr(
        "src.PacMan.validation_contracts.parser.ValidAppEntriesConfig",
        FakeConfig
    )
    return FakeConfig


# =========================================================
# 1. FIELD DISCOVERY AND RESOLUTION
# =========================================================

def test_resolve_unique_fields(config_model):
    result = DataProcessor.resolve_and_validate(
        app_name="PacMan",
        version="2.0"
    )

    assert result.app_entries.model_dump() == {
        "app_name": "PacMan",
        "version": "2.0"
    }


def test_resolve_ambiguous_fields(monkeypatch):
    class SubmodelA(BaseModel):
        shared: str

    class SubmodelB(BaseModel):
        shared: str

    class MultipleConfig(BaseModel):
        model_a: SubmodelA
        model_b: SubmodelB

    monkeypatch.setattr(
        "src.PacMan.validation_contracts.parser.ValidAppEntriesConfig",
        MultipleConfig
    )

    result = DataProcessor.resolve_and_validate(
        MODEL_A_SHARED="value_a",
        MODEL_B_SHARED="value_b"
    )

    assert result.model_a.shared == "value_a"
    assert result.model_b.shared == "value_b"


def test_ignore_generic_name_for_ambiguous_field(monkeypatch):
    class SubmodelA(BaseModel):
        shared: str | None = None

    class SubmodelB(BaseModel):
        shared: str | None = None

    class MultipleConfig(BaseModel):
        model_a: SubmodelA = Field(default_factory=SubmodelA)
        model_b: SubmodelB = Field(default_factory=SubmodelB)

    monkeypatch.setattr(
        "src.PacMan.validation_contracts.parser.ValidAppEntriesConfig",
        MultipleConfig
    )

    result = DataProcessor.resolve_and_validate(
        shared="incorrect"
    )

    assert result.model_a.shared is None
    assert result.model_b.shared is None


def test_ignore_unknown_kwargs(config_model):
    result = DataProcessor.resolve_and_validate(
        app_name="PacMan",
        version="2.0",
        unknown_field="ignored"
    )

    assert result.app_entries.app_name == "PacMan"
    assert result.app_entries.version == "2.0"


# =========================================================
# 2. FIELD OMISSION AND DEFAULTS
# =========================================================

def test_missing_field_uses_pydantic_default(config_model):
    result = DataProcessor.resolve_and_validate(
        app_name="PacMan"
    )

    assert result.app_entries.version == "1.0"


def test_none_value_is_omitted(config_model):
    result = DataProcessor.resolve_and_validate(
        app_name="PacMan",
        version=None
    )

    assert result.app_entries.version == "1.0"


def test_falsy_values_are_preserved(monkeypatch):
    class Submodel(BaseModel):
        value: int = 10

    class Config(BaseModel):
        settings: Submodel

    monkeypatch.setattr(
        "src.PacMan.validation_contracts.parser.ValidAppEntriesConfig",
        Config
    )

    result = DataProcessor.resolve_and_validate(value=0)

    assert result.settings.value == 0


def test_empty_submodel_payload_is_omitted(structural_config):
    result = DataProcessor.resolve_and_validate()

    assert result.payload == {}


def test_handle_empty_kwargs_with_defaults(monkeypatch):
    class Submodel(BaseModel):
        value: int = 10

    class Config(BaseModel):
        settings: Submodel = Field(default_factory=Submodel)

    monkeypatch.setattr(
        "src.PacMan.validation_contracts.parser.ValidAppEntriesConfig",
        Config
    )

    result = DataProcessor.resolve_and_validate()

    assert result.settings.value == 10


# =========================================================
# 3. PAYLOAD CONSTRUCTION AND RETURN
# =========================================================

def test_returns_config_instance(config_model):
    result = DataProcessor.resolve_and_validate(
        app_name="PacMan"
    )

    assert isinstance(result, TestValidConfig)


# =========================================================
# 4. PYDANTIC VALIDATION AND ERROR PROPAGATION
# =========================================================

def test_validation_error_is_logged_and_propagated(
    config_model,
    caplog
):
    with caplog.at_level(logging.ERROR):
        with pytest.raises(ValidationError):
            DataProcessor.resolve_and_validate(
                app_name=123,
                version="2.0"
            )

    assert (
        "DataProcessor.resolve_and_validate() failed: "
        "Configuration validation failed:"
    ) in caplog.text
    assert "app_name" in caplog.text


def test_validation_error_is_propagated(config_model):
    with pytest.raises(ValidationError):
        DataProcessor.resolve_and_validate(
            app_name=123,
            version="2.0"
        )


def test_unexpected_exception_is_logged_and_propagated(
    monkeypatch,
    caplog
):
    class Submodel(BaseModel):
        value: str

    class Config(BaseModel):
        settings: Submodel

    class FailingConfig:
        model_fields = Config.model_fields

        def __new__(cls, **kwargs):
            raise RuntimeError("Unexpected construction error")

    monkeypatch.setattr(
        "src.PacMan.validation_contracts.parser.ValidAppEntriesConfig",
        FailingConfig
    )

    with caplog.at_level(logging.ERROR):
        with pytest.raises(
            RuntimeError,
            match="Unexpected construction error"
        ):
            DataProcessor.resolve_and_validate(value="PacMan")

    assert "Unexpected construction error" in caplog.text


def test_validation_error_triggers_board_fallback(monkeypatch):
    class BoardModel(DefaultFallbackModel):
        nb_cells: int = 12

    class ConfigModel(BaseModel):
        board: BoardModel

    calls = []

    class FailingInitialConfig:
        model_fields = ConfigModel.model_fields

        def __new__(cls, **kwargs):
            calls.append(kwargs)

            if len(calls) == 1:
                raise ValidationError.from_exception_data(
                    "ConfigModel",
                    [
                        {
                            "type": "int_parsing",
                            "loc": ("board", "nb_cells"),
                            "input": "invalid",
                        }
                    ],
                )

            return SimpleNamespace(
                board=BoardModel(**kwargs["board"])
            )

    board_calls = []

    def fake_board_config(**kwargs):
        board_calls.append(kwargs)
        return BoardModel(**kwargs)

    monkeypatch.setattr(
        "src.PacMan.validation_contracts.parser.ValidAppEntriesConfig",
        FailingInitialConfig
    )

    monkeypatch.setattr(
        "src.PacMan.validation_contracts.parser.ValidBoardConfig",
        fake_board_config
    )

    result = DataProcessor.resolve_and_validate(nb_cells="invalid")

    assert board_calls == [{"nb_cells": "invalid"}]
    assert len(calls) == 2
    assert calls[1] == {
        "board": {"nb_cells": 12}
    }
    assert result.board.nb_cells == 12


# =========================================================
# 5. PARAMETERIZED BEHAVIOR
# =========================================================

@pytest.mark.parametrize(
    "kwargs",
    [
        {"app_name": "PacMan", "version": "2.0"},
        {"version": "2.0", "app_name": "PacMan"}
    ]
)
def test_resolve_fields_independently_of_keyword_order(
    config_model,
    kwargs
):
    result = DataProcessor.resolve_and_validate(**kwargs)

    assert result.app_entries.app_name == "PacMan"
    assert result.app_entries.version == "2.0"


# =========================================================
# 6. BOARD VALIDATION INTEGRATION
# =========================================================

def test_resolver_integrates_with_board_fallback():
    result = DataProcessor.resolve_and_validate(
        nb_cells=12,
        size=499,
        lives=7,
    )

    assert result.board.nb_cells == 12
    assert result.board.size == 500
    assert result.board.lives == 7
    assert result.board.walls_color == 0x0101F2
    assert result.board.pellet_color == 0xFFFFFF
    assert result.board.bg_color == 0x000000