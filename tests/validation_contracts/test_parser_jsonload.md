# DataProcessor — Unit Test Design
* **IN**: src\PacMan\validation_contracts\parser.py
* **METHOD**: load_dataset()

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

| Behavior | Level | Technique | How | Status |
|---|---|---|---|---|
| Load standard JSON object | Unit | Positive | Create a temporary JSON file containing nested objects, arrays and primitive values; assert the returned dictionary matches the expected structure | - |
| Load empty JSON object | Unit | Boundary | Create a file containing `{}` and assert the result is an empty dictionary | - |
| Load JSON with UTF-8 characters | Unit | Positive | Create a JSON file containing accents and emojis; assert all characters are correctly preserved | - |
| Remove full-line and inline `#` comments | Unit | Positive | Create a JSON file containing both comment positions; assert comments are removed and JSON content remains valid | - |
| Remove full-line and inline `//` comments | Unit | Positive | Create a JSON file containing both comment positions; assert comments are removed and JSON content remains valid | - |
| Remove multiline `/* */` comments | Unit | Positive | Create a JSON file containing multiline comments; assert comments are removed and JSON content remains valid | - |
| Preserve URLs containing `//` | Unit | Edge case | Include a URL inside a JSON string and assert its content remains unchanged | - |
| Preserve strings containing `/* */` | Unit | Edge case | Include comment-like syntax inside a JSON string and assert it remains unchanged | - |
| Preserve strings containing `#` | Unit | Edge case | Include `#` inside a JSON string and assert its content remains unchanged | - |
| Preserve escaped quotation marks | Unit | Edge case | Include escaped double quotes inside a JSON string and assert the resulting value is preserved | - |
| Preserve escaped backslashes | Unit | Edge case | Include escaped backslashes inside a JSON string and assert the resulting value is preserved | - |
| Handle mixed comment types | Unit | Combined scenario | Create a JSON file containing `#`, `//` and `/* */` comments together; assert all comments are removed and the resulting dictionary is correct | - |
| Preserve comment markers inside multiline string-like content | Unit | Edge case | Include escaped newline characters and comment-like syntax inside a JSON string; assert the string remains unchanged | - |
| Empty file raises SystemExit | Unit | Negative | Create a zero-byte file and assert `SystemExit` is raised | - |
| Malformed JSON raises SystemExit | Unit | Negative | Create a file containing invalid JSON syntax, such as a missing comma, and assert `SystemExit` is raised | - |
| Non-dictionary JSON root raises SystemExit | Unit | Parameterized / Negative | Parameterize JSON roots (`null`, array, string, number and boolean) and assert `SystemExit` is raised for each | - |
| Nonexistent file raises SystemExit | Unit | Negative | Provide a path to a file that does not exist and assert `SystemExit` is raised | - |