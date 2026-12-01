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

| Behavior | Test Level | Test Technique | How | Status |
|---|---|---|---|---|
| Apply ValidBoardConfig defaults | Unit | Positive | Instantiate the model without arguments; assert all declared default values are applied | - |
| Accept valid boundary values | Unit | Positive | Instantiate the model using the minimum and maximum permitted values for constrained fields; assert validation succeeds | - |
| Reject values outside permitted ranges | Unit | Negative | Parameterize values below minimum and above maximum for constrained fields; assert `ValidationError` is raised | - |
| Assemble board configuration from top-level fields | Unit | Positive | Instantiate `ValidAppEntriesConfig` using top-level board fields; assert the resulting nested `board` contains the corresponding values | - |
| Preserve an explicitly supplied board configuration | Unit | Edge Case | Instantiate `ValidAppEntriesConfig` with an existing `board` dictionary and top-level values; assert the supplied board configuration is preserved | - |