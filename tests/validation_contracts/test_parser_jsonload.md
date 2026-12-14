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

| Behavior | Level | Technique | How | Test Name | Status |
| --- | --- | --- | --- | --- | --- |
| Load standard JSON object | Unit | Positive | Create a temporary JSON file containing nested objects, arrays and primitive values; assert the returned dictionary matches the expected structure | `test_load_standard_json_object` | - |
| Load empty JSON object | Unit | Boundary | Create a file containing `{}` and assert the result is an empty dictionary | `test_load_empty_json_object` | - |
| Load JSON with UTF-8 characters | Unit | Positive | Create a JSON file containing accents and emojis; assert all characters are correctly preserved | `test_load_utf8_characters` | - |
| Remove full-line and inline `#` comments | Unit | Positive | Create a JSON file containing both comment positions; assert comments are removed and JSON content remains valid | `test_remove_hash_comments` | - |
| Remove full-line and inline `//` comments | Unit | Positive | Create a JSON file containing both comment positions; assert comments are removed and JSON content remains valid | `test_remove_slash_comments` | - |
| Remove multiline `/* */` comments | Unit | Positive | Create a JSON file containing multiline comments; assert comments are removed and JSON content remains valid | `test_remove_multiline_comments` | - |
| Preserve URLs containing `//` | Unit | Edge case | Include a URL inside a JSON string and assert its content remains unchanged | `test_preserve_urls_containing_double_slashes` | - |
| Preserve strings containing `/* */` | Unit | Edge case | Include comment-like syntax inside a JSON string and assert it remains unchanged | `test_preserve_strings_containing_multiline_comment_markers` | - |
| Preserve strings containing `#` | Unit | Edge case | Include `#` inside a JSON string and assert its content remains unchanged | `test_preserve_strings_containing_hash` | - |
| Preserve escaped quotation marks | Unit | Edge case | Include escaped double quotes inside a JSON string and assert the resulting value is preserved | `test_preserve_escaped_quotation_marks` | - |
| Preserve escaped backslashes | Unit | Edge case | Include escaped backslashes inside a JSON string and assert the resulting value is preserved | `test_preserve_escaped_backslashes` | - |
| Handle mixed comment types | Unit | Combined scenario | Create a JSON file containing `#`, `//` and `/* */` comments together; assert all comments are removed and the resulting dictionary is correct | `test_remove_mixed_comment_types` | - |
| Preserve comment markers inside multiline string-like content | Unit | Edge case | Include escaped newline characters and comment-like syntax inside a JSON string; assert the string remains unchanged | `test_preserve_comment_markers_in_multiline_string_content` | - |
| Empty file raises SystemExit | Unit | Negative | Create a zero-byte file and assert `SystemExit` is raised | `test_empty_file_raises_system_exit` | - |
| Malformed JSON raises SystemExit | Unit | Negative | Create a file containing invalid JSON syntax, such as a missing comma, and assert `SystemExit` is raised | `test_malformed_json_raises_system_exit` | - |
| Non-dictionary JSON root raises SystemExit | Unit | Parameterized / Negative | Parameterize JSON roots (`null`, array, string, number and boolean) and assert `SystemExit` is raised for each | `test_non_dictionary_json_root_raises_system_exit` | - |
| Nonexistent file raises SystemExit | Unit | Negative | Provide a path to a file that does not exist and assert `SystemExit` is raised | `test_nonexistent_file_raises_system_exit` | - |
