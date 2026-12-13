# DataProcessor — Unit Test Design

* **IN**: src\PacMan\validation_contracts\parser.py
* **METHOD**: resolve_and_validate()

## Revision

* Status:
  * -: unchanged
  * m: modified
  * a: added
  * r: removed

* Test Levels:
  * **Unit**: Tests the method in isolation, using mocks where necessary (synthetic inputs are relevant).
  * **Integration**: Tests the interaction between JSON, kwargs and Pydantic.

* Test Techniques:
  * **Positive**: Verify expected behavior with valid inputs.
  * **Negative**: Verify behavior with invalid inputs.
  * **Edge Case**: Test unusual but possible conditions.
  * **Exception Handling**: Verify exceptions are handled or propagated correctly.
  * **Parameterized**: Runs the same test with multiple input variations.

## Current valid tests

| Responsibility | Tested in | Not repeated in |
| --- | --- | --- |
| Submodel discovery and field resolution | A | B, C |
| Payload construction | B | C |
| Model construction and validation delegation | C | A, B |
| Fallback through Pydantic dependencies | C | Previous project tests |
| Exception handling | D | A, B, C |

| Behavior | Test Level | Test Technique | How | Test Name | Status |
| --- | --- | --- | --- | --- | --- |
| Resolve unique and multiple fields within a submodel | Unit | Positive | Provide values for multiple fields occurring in a synthetic submodel; assert each value is assigned to the correct field | `test_resolve_unique_fields` | - |
| Resolve ambiguous fields using submodel-prefixed keyword names | Unit | Positive | Provide synthetic submodels with overlapping field names; provide values using the MODELNAME_FIELDNAME convention and assert correct assignment | `test_resolve_ambiguous_fields` | - |
| Ignore generic keyword names for ambiguous fields | Unit | Negative | Provide a generic keyword for a field occurring in multiple synthetic submodels; assert it is not assigned to any of those fields | `test_ignore_generic_name_for_ambiguous_field` | - |
| Ignore unknown keyword arguments | Unit | Edge Case | Provide additional keyword arguments that do not correspond to any model field; assert they are ignored | `test_ignore_unknown_kwargs` | - |
| Use configuration values supplied through parameters | Integration | Positive | Provide configuration values originating from an already-loaded JSON dictionary; assert the corresponding values are assigned to the correct fields | - | - |
| Use Pydantic defaults when configuration values are absent | Integration | Edge Case | Omit a field from the configuration parameters; assert the resulting model contains its Pydantic default | `test_missing_field_uses_pydantic_default` | - |
| Omit fields absent from configuration parameters | Unit | Edge Case | Provide neither a value nor a default for a synthetic model field; assert the field is omitted from the constructed payload | - | - |
| Return an instance of the configured Pydantic model | Unit | Positive | Provide valid values to the configured Pydantic model; assert the returned object is an instance of that model | `test_returns_config_instance` | - |
| Handle empty configuration parameters | Integration | Edge Case | Provide an empty configuration dictionary; assert Pydantic defaults are applied | `test_handle_empty_kwargs_with_defaults` | - |
| Omit empty submodel payloads | Unit | Edge Case | Use a synthetic model containing a submodel; provide no values for that submodel and assert it is omitted from the constructor payload | `test_empty_submodel_payload_is_omitted` | - |
| Delegate field validation and fallback to Pydantic | Unit | Positive | Provide invalid field values; assert the resulting configuration contains the corresponding Pydantic defaults | - | - |
| Preserve valid values when other fields fall back | Unit | Edge Case | Provide a mixture of valid and invalid values; assert valid values remain unchanged while invalid values receive defaults | `test_resolver_integrates_with_board_fallback` | - |
| Log unrecoverable Pydantic validation errors | Unit | Exception Handling | Trigger an unrecoverable ValidationError using a synthetic Pydantic model; assert the error message is logged with the configured log prefix and validation details | `test_validation_error_is_logged_and_propagated` | - |
| Propagate unrecoverable Pydantic validation errors | Unit | Exception Handling | Trigger an unrecoverable ValidationError using a synthetic Pydantic model; assert the original exception is propagated after fallback fails | `test_validation_error_is_propagated` | - |
| Propagate unexpected exceptions during model construction | Unit | Exception Handling | Make synthetic model construction raise an unexpected exception; assert the original exception is logged and propagated | `test_unexpected_exception_is_logged_and_propagated` | - |
| Resolve fields independently of keyword argument order | Unit | Parameterized | Provide identical keyword arguments in different orders; assert the resulting model values are identical | `test_resolve_fields_independently_of_keyword_order` | - |
| Trigger board fallback after initial validation failure | Integration | Exception Handling | Trigger a ValidationError during initial ValidAppEntriesConfig construction; assert that ValidBoardConfig is constructed from payload[model_name] and ValidAppEntriesConfig is retried with the resulting board | `test_validation_error_triggers_board_fallback` | m |
| Integrate resolver with configuration validation and fallback | Integration | Positive | Call the resolver with a mixture of valid and invalid board values; assert valid values are preserved and invalid values receive their declared Pydantic defaults | `test_resolver_integrates_with_board_fallback` | - |

## Previous tests

### 2

| Responsibility | Tested in | Not repeated in |
| --- | --- | --- |
| Submodel discovery and field resolution | A | B, C |
| Payload construction | B | C |
| Model construction and validation delegation | C | A, B |
| Fallback through Pydantic dependencies | C | Previous project tests |
| Exception handling | D | A, B, C |

| Behavior | Test Level | Test Technique | How | Status |
| --- | --- | --- | --- | --- |
| Resolve unique and multiple fields within a submodel | Unit | Positive | Provide values for multiple fields occurring in a synthetic submodel; assert each value is assigned to the correct field | m |
| Resolve ambiguous fields using submodel-prefixed keyword names | Unit | Positive | Provide synthetic submodels with overlapping field names; provide values using the MODELNAME_FIELDNAME convention and assert correct assignment | - |
| Ignore generic keyword names for ambiguous fields | Unit | Negative | Provide a generic keyword for a field occurring in multiple synthetic submodels; assert it is not assigned to any of those fields | - |
| Ignore unknown keyword arguments | Unit | Edge Case | Provide additional keyword arguments that do not correspond to any model field; assert they are ignored | - |
| Use configuration values supplied through parameters | Integration | Positive | Provide configuration values originating from an already-loaded JSON dictionary; assert the corresponding values are assigned to the correct fields | m |
| Use Pydantic defaults when configuration values are absent | Integration | Edge Case | Omit a field from the configuration parameters; assert the resulting model contains its Pydantic default | m |
| Omit fields absent from configuration parameters | Unit | Edge Case | Provide neither a value nor a default for a synthetic model field; assert the field is omitted from the constructed payload | m |
| Return an instance of the configured Pydantic model | Unit | Positive | Provide valid values to the configured Pydantic model; assert the returned object is an instance of that model | - |
| Handle empty configuration parameters | Integration | Edge Case | Provide an empty configuration dictionary; assert Pydantic defaults are applied | m |
| Omit empty submodel payloads | Unit | Edge Case | Use a synthetic model containing a submodel; provide no values for that submodel and assert it is omitted from the constructor payload | a |
| Delegate field validation and fallback to Pydantic | Unit | Positive | Provide invalid field values; assert the resulting configuration contains the corresponding Pydantic defaults | a |
| Preserve valid values when other fields fall back | Unit | Edge Case | Provide a mixture of valid and invalid values; assert valid values remain unchanged while invalid values receive defaults | a |
| Log unrecoverable Pydantic validation errors | Unit | Exception Handling | Trigger an unrecoverable ValidationError using a synthetic Pydantic model; assert the error message is logged with the configured log prefix and validation details | m |
| Propagate unrecoverable Pydantic validation errors | Unit | Exception Handling | Trigger an unrecoverable ValidationError using a synthetic Pydantic model; assert the original exception is propagated after fallback fails | m |
| Propagate unexpected exceptions during model construction | Unit | Exception Handling | Make synthetic model construction raise an unexpected exception; assert the original exception is logged and propagated | m |
| Resolve fields independently of keyword argument order | Unit | Parameterized | Provide identical keyword arguments in different orders; assert the resulting model values are identical | - |
| Resolve multiple fields within a submodel (separate redundant test) | Unit | Positive | Repeat the same multiple-field resolution scenario already covered by the combined test | r |
| Construct expected submodel payload (separate redundant test) | Unit | Positive | Repeat the payload assertions already covered by the combined multiple-field resolution test | r |
| Prioritize kwargs over JSON values | Integration | Positive | Provide different values for the same field through kwargs and JSON; assert the kwargs value is assigned | r |
| Prioritize kwargs explicitly set to None | Integration | Edge Case | Provide a JSON value and explicitly pass None through kwargs; assert the expected None-handling behavior | r |
| Integrate resolver with configuration validation and fallback | Integration | Positive | Call the resolver with a mixture of valid and invalid board values; assert valid values are preserved and invalid values receive their declared Pydantic defaults | a |

| Trigger board fallback after initial validation failure | Integration | Exception Handling | Trigger a `ValidationError` during initial `ValidAppEntriesConfig` construction; assert that `ValidBoardConfig` is constructed from `payload[model_name]` and `ValidAppEntriesConfig` is retried with the resulting board | a |

### 1

| Behavior | Test Level | Test Technique | How | Status |
| --- | --- | --- | --- | --- |
| Resolve unique fields using generic keyword names | Unit | Positive | Provide values for fields occurring in only one synthetic submodel; assert each value is assigned to the correct field | m |
| Resolve ambiguous fields using submodel-prefixed keyword names | Unit | Positive | Provide synthetic submodels with overlapping field names; provide values using the MODELNAME_FIELDNAME convention and assert correct assignment | m |
| Ignore generic keyword names for ambiguous fields | Unit | Negative | Provide a generic keyword for a field occurring in multiple synthetic submodels; assert it is not assigned to any of those fields | m |
| Resolve multiple fields within a submodel | Unit | Positive | Provide values for multiple fields in a synthetic submodel; assert all values are assigned to their corresponding fields | m |
| Ignore unknown keyword arguments | Unit | Edge Case | Provide additional keyword arguments that do not correspond to any model field; assert they are ignored | - |
| Prioritize kwargs over JSON values | Integration | Positive | Provide different values for the same field through kwargs and JSON; assert the kwargs value is assigned | - |
| Use JSON values when kwargs are absent | Integration | Positive | Provide a JSON value without a corresponding keyword argument; assert the JSON value is assigned | - |
| Use Pydantic defaults when values are absent from kwargs and JSON | Integration | Edge Case | Omit a field from both sources; assert the resulting model contains its Pydantic default | - |
| Prioritize kwargs explicitly set to None | Integration | Edge Case | Provide a JSON value and explicitly pass None through kwargs; assert the expected None-handling behavior | - |
| Omit fields absent from kwargs | Unit | Edge Case | Provide neither a value nor a default for a synthetic model field; assert the field is omitted from the constructed payload | m |
| Return an instance of the configured Pydantic model | Unit | Positive | Provide valid values to the configured Pydantic model; assert the returned object is an instance of that model | m |
| Handle empty kwargs | Unit | Edge Case | Call the method without keyword arguments; assert a default configuration is returned through Pydantic defaults | m |
| Omit empty submodel payloads | Unit | Edge Case | Use a synthetic model containing a submodel; provide no values for that submodel and assert it is omitted from the constructor payload | a |
| Delegate field validation and fallback to Pydantic | Unit | Positive | Provide invalid field values; assert the resulting configuration contains the corresponding Pydantic defaults | a |
| Preserve valid values when other fields fall back | Unit | Edge Case | Provide a mixture of valid and invalid values; assert valid values remain unchanged while invalid values receive defaults | a |
| Log Pydantic validation errors | Unit | Exception Handling | Trigger a ValidationError using a synthetic Pydantic model; assert the error message is logged with the configured log prefix and validation details | m |
| Propagate Pydantic validation errors | Unit | Exception Handling | Trigger a ValidationError using a synthetic Pydantic model; assert the original exception is propagated | m |
| Propagate unexpected exceptions during model construction | Unit | Exception Handling | Make synthetic model construction raise an unexpected exception; assert the original exception is logged and propagated | m |
| Resolve fields independently of keyword argument order | Unit | Parameterized | Provide identical keyword arguments in different orders; assert the resulting model values are identical | - |

### 0

| Behavior | Test Level | Test Technique | How | Status |
| --- | --- | --- | --- | --- |
| Resolve unique fields using generic keyword names | Unit | Positive | Provide values for fields occurring in only one submodel; assert each value is assigned to the correct field | - |
| Resolve ambiguous fields using submodel-prefixed keyword names | Unit | Positive | Provide a value using the `MODELNAME_FIELDNAME` convention; assert it is assigned to the correct field | - |
| Ignore generic keyword names for ambiguous fields | Unit | Negative | Provide a generic keyword for a field occurring in multiple submodels; assert it is not assigned to any of those fields | - |
| Resolve multiple fields within a submodel | Unit | Positive | Provide values for multiple fields; assert all values are assigned to their corresponding fields | - |
| Ignore unknown keyword arguments | Unit | Edge Case | Provide additional keyword arguments that do not correspond to any model field; assert they are ignored | - |
| Prioritize kwargs over JSON values | Integration | Positive | Provide different values for the same field through kwargs and JSON; assert the kwargs value is assigned | - |
| Use JSON values when kwargs are absent | Integration | Positive | Provide a JSON value without a corresponding keyword argument; assert the JSON value is assigned | - |
| Use Pydantic defaults when values are absent from kwargs and JSON | Integration | Edge Case | Omit a field from both sources; assert the resulting model contains its Pydantic default | - |
| Prioritize kwargs explicitly set to None | Integration | Edge Case | Provide a JSON value and explicitly pass `None` through kwargs; assert the expected None-handling behavior | - |
| Omit fields absent from kwargs and JSON | Unit | Edge Case | Provide neither source for a field without a Pydantic default; assert the field is omitted from the payload | - |
| Return an instance of ValidAppEntriesConfig | Unit | Positive | Provide valid values; assert the returned object is an instance of `ValidAppEntriesConfig` | - |
| Handle empty kwargs and JSON payloads | Integration | Edge Case | Call the method without providing values; assert Pydantic defaults are applied or required-field validation errors are raised | - |
| Log Pydantic validation errors | Unit | Exception Handling | Trigger a Pydantic `ValidationError`; assert the error is logged with the function name and validation details | - |
| Propagate Pydantic validation errors | Unit | Exception Handling | Trigger a Pydantic `ValidationError`; assert the original exception is re-raised after being logged | - |
| Propagate unexpected exceptions during model construction | Unit | Exception Handling | Make model construction raise an unexpected exception; assert the exception is propagated | - |
| Resolve fields independently of keyword argument order | Unit | Parameterized | Provide identical keyword arguments in different orders; assert the resulting model values are identical | - |
