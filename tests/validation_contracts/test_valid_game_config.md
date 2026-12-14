# Validation Contracts — Unit Test Design

* **IN**: src\PacMan\validation_contracts\valid_game_config.py
* **CLASSES**: ValidBoardConfig, ValidAppEntriesConfig

## Revision

* Status:
  * -: unchanged
  * m: modified
  * a: added
  * r: removed

* Test Levels:
  * **Unit**: Tests the method in isolation, using mocks where necessary (synthetic inputs are relevant).

* Test Techniques:
  * **Positive**: Verify expected behavior with valid inputs.
  * **Negative**: Verify behavior with invalid inputs.
  * **Edge Case**: Test unusual but possible conditions.

## Current valid tests

| Responsibility | Tested in | Not repeated in |
| --- | --- | --- |
| Hexadecimal recognition | A | C |
| Generic fallback mechanism | B | C |
| Board-specific constraints/defaults | C | D |
| Top-level configuration assembly | D | A, B |
| Hexadecimal conversion | D | A |
| Composite integration | D | A, B |

### A. is_valid_hex()

| Behavior | Test Level | Test Technique | How | Test Name | Status |
| --- | --- | --- | --- | --- | --- |
| Accept valid hexadecimal strings | Unit | Positive | Test correctly formatted `0x` strings containing six hexadecimal digits | `test_is_valid_hex_accepts_valid_values` | a |
| Reject invalid hexadecimal strings | Unit | Negative | Test incorrect prefixes, lengths and non-hexadecimal characters | `test_is_valid_hex_rejects_invalid_strings` | a |
| Reject empty strings and non-string values | Unit | Edge Case | Test empty strings, None and other non-string inputs | `test_is_valid_hex_rejects_non_string_values` | a |

### B. DefaultFallbackModel

| Behavior | Test Level | Test Technique | How | Test Name | Status |
| --- | --- | --- | --- | --- | --- |
| Apply declared defaults | Unit | Positive | Instantiate a test-specific subclass without arguments; assert all declared defaults | `test_fallback_model_applies_declared_defaults` | a |
| Preserve valid explicitly supplied values | Unit | Positive | Supply valid non-default values; assert they remain unchanged | `test_fallback_model_preserves_valid_values` | a |
| Replace invalid optional fields with defaults | Unit | Positive | Supply invalid values; assert corresponding defaults are applied | `test_fallback_model_replaces_invalid_optional_field` | a |
| Preserve valid fields when another field is invalid | Unit | Edge Case | Mix valid and invalid values; assert only invalid fields fall back | `test_fallback_model_preserves_valid_fields_when_another_is_invalid` | a |
| Reject invalid required fields without defaults | Unit | Negative | Supply an invalid value to a required field; assert ValidationError | `test_fallback_model_rejects_invalid_required_field` | a |
| Handle multiple invalid fields | Unit | Edge Case | Supply several invalid fields; assert all eligible fields fall back | `test_fallback_model_handles_multiple_invalid_fields` | a |

### C. ValidBoardConfig

| Behavior | Test Level | Test Technique | How | Test Name | Status |
| --- | --- | --- | --- | --- | --- |
| Apply ValidBoardConfig defaults | Unit | Positive | Instantiate the model without arguments; assert all declared default values are applied | `test_board_config_applies_defaults` | - |
| Accept valid boundary values | Unit | Positive | Instantiate the model using the minimum and maximum permitted values for constrained fields; assert validation succeeds | `test_board_config_accepts_valid_boundary_values` | - |
| Replace out-of-range values with defaults | Unit | Positive | Parameterize values below minimum and above maximum for constrained fields; assert the corresponding default is applied | `test_board_config_replaces_out_of_range_values_with_defaults` | m |
| Preserve valid explicitly supplied values | Unit | Positive | Supply valid non-default values within the permitted ranges; assert they remain unchanged | `test_board_config_preserves_valid_non_default_values` | a |

### D. ValidAppEntriesConfig

#### D1. Configuration assembly

| Behavior | Test Level | Test Technique | How | Test Name | Status |
| --- | --- | --- | --- | --- | --- |
| Assemble board configuration from top-level fields | Unit | Positive | Instantiate ValidAppEntriesConfig using top-level board fields; assert the resulting nested board contains the corresponding values | `test_app_entries_assembles_board_from_top_level_fields` | - |
| Preserve an explicitly supplied board configuration | Unit | Edge Case | Instantiate ValidAppEntriesConfig with an existing board dictionary and top-level values; assert the supplied board configuration takes precedence | `test_app_entries_preserves_explicit_board_configuration` | - |
| Handle missing top-level configuration fields | Unit | Edge Case | Omit optional top-level fields and verify board defaults are applied | `test_app_entries_applies_defaults_when_top_level_fields_are_missing` | a |

#### D2. Nested configuration handling

| Behavior | Test Level | Test Technique | How | Test Name | Status |
| --- | --- | --- | --- | --- | --- |
| Accept a complete nested board configuration | Unit | Positive | Supply all board fields through board; assert the resulting configuration | `test_app_entries_accepts_complete_nested_board_configuration` | a |
| Accept a partial nested board configuration | Unit | Edge Case | Supply only some board fields; verify defaults are applied to omitted fields | `test_app_entries_accepts_partial_nested_board_configuration` | a |
| Handle an empty nested board configuration | Unit | Edge Case | Supply `board={}`; verify all board defaults are applied | `test_app_entries_applies_defaults_to_empty_nested_board` | a |

#### D3. Colour preprocessing

| Behavior | Test Level | Test Technique | How | Test Name | Status |
| --- | --- | --- | --- | --- | --- |
| Convert valid hexadecimal colour strings | Unit | Positive | Supply valid hexadecimal strings for the colour fields; assert integer values in the resulting board | `test_app_entries_converts_hexadecimal_colours` | a |
| Preserve integer colour values | Unit | Positive | Supply integer colour values; assert they remain unchanged | `test_app_entries_preserves_integer_colours` | a |
| Pass malformed hexadecimal values to board validation | Unit | Positive | Supply malformed hexadecimal strings; verify they reach board validation and trigger the corresponding fallback behaviour | `test_app_entries_falls_back_on_malformed_hexadecimal_colours` | a |

#### D4. Integration with board validation

| Behavior | Test Level | Test Technique | How | Test Name | Status |
| --- | --- | --- | --- | --- | --- |
| Apply board defaults to invalid nested values | Unit | Positive | Supply invalid board values through ValidAppEntriesConfig; verify the corresponding defaults are applied | `test_app_entries_applies_board_defaults_to_invalid_nested_values` | redundant? |
| Preserve valid nested values alongside invalid values | Unit | Positive | Mix valid and invalid board values; verify valid values survive and invalid ones fall back | `test_app_entries_preserves_valid_values_alongside_invalid_values` | a |

## Previous Tests

### 0

| Behavior | Test Level | Test Technique | How | Status |
| --- | --- | --- | --- | --- |
| Apply ValidBoardConfig defaults | Unit | Positive | Instantiate the model without arguments; assert all declared default values are applied | - |
| Accept valid boundary values | Unit | Positive | Instantiate the model using the minimum and maximum permitted values for constrained fields; assert validation succeeds | - |
| Reject values outside permitted ranges | Unit | Negative | Parameterize values below minimum and above maximum for constrained fields; assert `ValidationError` is raised | - |
| Assemble board configuration from top-level fields | Unit | Positive | Instantiate `ValidAppEntriesConfig` using top-level board fields; assert the resulting nested `board` contains the corresponding values | - |
| Preserve an explicitly supplied board configuration | Unit | Edge Case | Instantiate `ValidAppEntriesConfig` with an existing `board` dictionary and top-level values; assert the supplied board configuration is preserved | - |
