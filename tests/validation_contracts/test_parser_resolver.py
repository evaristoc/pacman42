
import logging

import pytest
from pydantic import BaseModel, ValidationError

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

    assert result.app_entries.app_name == "PacMan"
    assert result.app_entries.version == "2.0"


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


# def test_ignore_generic_name_for_ambiguous_field(monkeypatch):
#     class SubmodelA(BaseModel):
#         shared: str

#     class SubmodelB(BaseModel):
#         shared: str

#     class MultipleConfig(BaseModel):
#         model_a: SubmodelA
#         model_b: SubmodelB

#     monkeypatch.setattr(
#         "src.PacMan.validation_contracts.parser.ValidAppEntriesConfig",
#         MultipleConfig
#     )

#     with pytest.raises(ValidationError):
#         DataProcessor.resolve_and_validate(
#             shared="incorrect"
#         )


def test_resolve_multiple_fields_within_submodel(config_model):
    result = DataProcessor.resolve_and_validate(
        app_name="PacMan",
        version="2.0"
    )

    assert result.app_entries.model_dump() == {
        "app_name": "PacMan",
        "version": "2.0"
    }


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


def test_falsy_values_are_preserved():
    class Submodel(BaseModel):
        value: str | int | bool

    class Config(BaseModel):
        settings: Submodel

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            "src.PacMan.validation_contracts.parser.ValidAppEntriesConfig",
            Config
        )

        result = DataProcessor.resolve_and_validate(value=0)

    assert result.settings.value == 0


def test_omit_fields_absent_from_kwargs(structural_config):
    result = DataProcessor.resolve_and_validate()

    assert result.payload == {}


def test_empty_submodel_payload_is_omitted(structural_config):
    result = DataProcessor.resolve_and_validate()

    assert "app_entries" not in result.payload


# def test_handle_empty_kwargs(config_model):
#     with pytest.raises(ValidationError):
#         DataProcessor.resolve_and_validate()


# =========================================================
# 3. PAYLOAD CONSTRUCTION AND RETURN
# =========================================================

def test_returns_config_instance(config_model):
    result = DataProcessor.resolve_and_validate(
        app_name="PacMan"
    )

    assert isinstance(result, TestValidConfig)


def test_constructs_expected_submodel_payload(config_model):
    result = DataProcessor.resolve_and_validate(
        app_name="PacMan",
        version="2.0"
    )

    assert result.app_entries.model_dump() == {
        "app_name": "PacMan",
        "version": "2.0"
    }


# =========================================================
# 4. PYDANTIC VALIDATION AND ERROR PROPAGATION
# =========================================================

def test_validation_error_is_logged(config_model, caplog):
    with caplog.at_level(logging.ERROR):
        with pytest.raises(ValidationError):
            DataProcessor.resolve_and_validate(
                app_name=123,
                version="2.0"
            )

    assert "Configuration validation failed:" in caplog.text
    assert "app_name" in caplog.text


def test_validation_error_is_propagated(config_model):
    with pytest.raises(ValidationError) as raised:
        DataProcessor.resolve_and_validate(
            app_name=123,
            version="2.0"
        )

    assert isinstance(raised.value, ValidationError)


def test_unexpected_exception_is_propagated(monkeypatch):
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

    with pytest.raises(
        RuntimeError,
        match="Unexpected construction error"
    ):
        DataProcessor.resolve_and_validate(value="PacMan")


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
