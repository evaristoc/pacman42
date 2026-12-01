import pytest

# Adjust this import if DataProcessor lives in a different module.
from src.PacMan.validation_contracts.parser import DataProcessor


def write_dataset(tmp_path, content: str):
    """Create a temporary JSON dataset."""
    file_path = tmp_path / "dataset.json"
    file_path.write_text(content, encoding="utf-8")
    return str(file_path)


# ============================================================
# A. Basic functionality
# ============================================================

def test_load_standard_json_object(tmp_path):
    content = """
    {
        "name": "PacMan",
        "settings": {
            "difficulty": "hard",
            "lives": 3
        },
        "levels": [1, 2, 3],
        "enabled": true
    }
    """

    path = write_dataset(tmp_path, content)

    result = DataProcessor.load_dataset(path)

    assert isinstance(result, dict)
    assert result == {
        "name": "PacMan",
        "settings": {
            "difficulty": "hard",
            "lives": 3
        },
        "levels": [1, 2, 3],
        "enabled": True
    }


def test_load_empty_json_object(tmp_path):
    path = write_dataset(tmp_path, "{}")

    result = DataProcessor.load_dataset(path)

    assert result == {}
    assert isinstance(result, dict)


def test_load_utf8_characters(tmp_path):
    content = '{"name": "Café", "emoji": "👾", "language": "日本語"}'

    path = write_dataset(tmp_path, content)

    result = DataProcessor.load_dataset(path)

    assert result == {
        "name": "Café",
        "emoji": "👾",
        "language": "日本語"
    }


# ============================================================
# B. Comment handling and regex resilience
# ============================================================

def test_remove_hash_comments(tmp_path):
    content = """
    # Full-line comment
    {
        "first": 1, # Inline comment
        "second": 2
    }
    """

    path = write_dataset(tmp_path, content)

    result = DataProcessor.load_dataset(path)

    assert result == {
        "first": 1,
        "second": 2
    }


def test_remove_slash_comments(tmp_path):
    content = """
    // Full-line comment
    {
        "first": 1, // Inline comment
        "second": 2
    }
    """

    path = write_dataset(tmp_path, content)

    result = DataProcessor.load_dataset(path)

    assert result == {
        "first": 1,
        "second": 2
    }


def test_remove_multiline_comments(tmp_path):
    content = """
    {
        "first": 1,
        /*
            This is a multiline comment.
            It should be completely removed.
        */
        "second": 2
    }
    """

    path = write_dataset(tmp_path, content)

    result = DataProcessor.load_dataset(path)

    assert result == {
        "first": 1,
        "second": 2
    }


def test_preserve_urls_containing_double_slashes(tmp_path):
    content = r'{"url": "https://example.com/api/v1"}'

    path = write_dataset(tmp_path, content)

    result = DataProcessor.load_dataset(path)

    assert result["url"] == "https://example.com/api/v1"


def test_preserve_strings_containing_multiline_comment_markers(tmp_path):
    content = r'{"message": "This /* is not a comment */"}'

    path = write_dataset(tmp_path, content)

    result = DataProcessor.load_dataset(path)

    assert result["message"] == "This /* is not a comment */"


def test_preserve_strings_containing_hash(tmp_path):
    content = r'{"message": "Use #hashtags in this text"}'

    path = write_dataset(tmp_path, content)

    result = DataProcessor.load_dataset(path)

    assert result["message"] == "Use #hashtags in this text"


def test_preserve_escaped_quotation_marks(tmp_path):
    content = r'{"message": "She said: \"Hello world!\""}'

    path = write_dataset(tmp_path, content)

    result = DataProcessor.load_dataset(path)

    assert result["message"] == 'She said: "Hello world!"'


def test_preserve_escaped_backslashes(tmp_path):
    content = r'{"path": "C:\\folder\\file.txt"}'

    path = write_dataset(tmp_path, content)

    result = DataProcessor.load_dataset(path)

    assert result["path"] == "C:\\folder\\file.txt"


def test_remove_mixed_comment_types(tmp_path):
    content = """
    # Hash comment
    {
        "first": 1, // Slash comment
        /*
            Multiline comment
        */
        "second": 2, # Another hash comment
        "third": 3
    }
    """

    path = write_dataset(tmp_path, content)

    result = DataProcessor.load_dataset(path)

    assert result == {
        "first": 1,
        "second": 2,
        "third": 3
    }


def test_preserve_comment_markers_in_multiline_string_content(tmp_path):
    content = r'{"message": "First line\n// Second line\n/* Third line */\n# Fourth line"}'

    path = write_dataset(tmp_path, content)

    result = DataProcessor.load_dataset(path)

    assert result["message"] == (
        "First line\n"
        "// Second line\n"
        "/* Third line */\n"
        "# Fourth line"
    )


# ============================================================
# C. Invalid JSON and return contract
# ============================================================

def test_empty_file_raises_system_exit(tmp_path):
    path = write_dataset(tmp_path, "")

    with pytest.raises(SystemExit):
        DataProcessor.load_dataset(path)


def test_malformed_json_raises_system_exit(tmp_path):
    content = '{"name": "PacMan" "lives": 3}'

    path = write_dataset(tmp_path, content)

    with pytest.raises(SystemExit):
        DataProcessor.load_dataset(path)


@pytest.mark.parametrize(
    "content",
    [
        "null",
        "[]",
        '"hello"',
        "123",
        "true",
        "false"
    ]
)
def test_non_dictionary_json_root_raises_system_exit(tmp_path, content):
    path = write_dataset(tmp_path, content)

    with pytest.raises(SystemExit):
        DataProcessor.load_dataset(path)


# ============================================================
# D. Filesystem resilience
# ============================================================

def test_nonexistent_file_raises_system_exit(tmp_path):
    path = str(tmp_path / "nonexistent.json")

    with pytest.raises(SystemExit):
        DataProcessor.load_dataset(path)