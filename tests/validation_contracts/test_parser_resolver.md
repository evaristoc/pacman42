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

| Behavior | Test Level | Test Technique | How | Status |
|---|---|---|---|---|
| Resolve unique fields using generic keyword names | Unit | Positive | Provide values for fields occurring in only one synthetic submodel; assert each value is assigned to the correct field | m |
| Resolve ambiguous fields using submodel-prefixed keyword names | Unit | Positive | Provide synthetic submodels with overlapping field names; provide values using the `MODELNAME_FIELDNAME` convention and assert correct assignment | m |
| Ignore generic keyword names for ambiguous fields | Unit | Negative | Provide a generic keyword for a field occurring in multiple synthetic submodels; assert it is not assigned to any of those fields | m |
| Resolve multiple fields within a submodel | Unit | Positive | Provide values for multiple fields in a synthetic submodel; assert all values are assigned to their corresponding fields | m |
| Ignore unknown keyword arguments | Unit | Edge Case | Provide additional keyword arguments that do not correspond to any model field; assert they are ignored | - |
| Prioritize kwargs over JSON values | Integration | Positive | Provide different values for the same field through kwargs and JSON; assert the kwargs value is assigned | - |
| Use JSON values when kwargs are absent | Integration | Positive | Provide a JSON value without a corresponding keyword argument; assert the JSON value is assigned | - |
| Use Pydantic defaults when values are absent from kwargs and JSON | Integration | Edge Case | Omit a field from both sources; assert the resulting model contains its Pydantic default | - |
| Prioritize kwargs explicitly set to None | Integration | Edge Case | Provide a JSON value and explicitly pass `None` through kwargs; assert the expected None-handling behavior | - |
| Omit fields absent from kwargs | Unit | Edge Case | Provide neither a value nor a default for a synthetic model field; assert the field is omitted from the constructed payload | m |
| Return an instance of the configured Pydantic model | Unit | Positive | Provide valid values to a synthetic Pydantic model; assert the returned object is an instance of that model | m |
| Handle empty kwargs | Unit | Edge Case | Call the method without keyword arguments; assert empty submodel payloads are omitted and Pydantic defaults or required-field validation apply | m |
| Omit empty submodel payloads | Unit | Edge Case | Use a synthetic model containing a submodel; provide no values for that submodel and assert it is omitted from the constructor payload | a |
| Log Pydantic validation errors | Unit | Exception Handling | Trigger a `ValidationError` using a synthetic Pydantic model; assert the error message is logged with the configured log prefix and validation details | m |
| Propagate Pydantic validation errors | Unit | Exception Handling | Trigger a `ValidationError` using a synthetic Pydantic model; assert the original exception is re-raised | m |
| Propagate unexpected exceptions during model construction | Unit | Exception Handling | Make synthetic model construction raise an unexpected exception; assert the exception is propagated | m |
| Resolve fields independently of keyword argument order | Unit | Parameterized | Provide identical keyword arguments in different orders; assert the resulting model values are identical | - |

## Last Previous ones

| Behavior | Test Level | Test Technique | How | Status |
|---|---|---|---|---|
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