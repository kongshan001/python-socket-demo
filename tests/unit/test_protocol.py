"""Unit tests for protocol encoding/decoding."""

import pytest
from common.protocol import encode_message, decode_message, MAX_MESSAGE_SIZE
from common.exceptions import InvalidMessageFormat, MessageTooLargeError


def test_encode_decode_round_trip():
    """Test that encoding and decoding produces the same data."""
    original = {
        "type": "text",
        "content": "Hello, World!",
        "timestamp": 1234567890.123,
        "message_id": "test-uuid"
    }

    encoded = encode_message(original)
    decoded = decode_message(encoded)

    assert decoded == original


def test_encode_with_unicode():
    """Test encoding messages with Unicode characters."""
    data = {
        "type": "text",
        "content": "你好世界 🌍",
        "timestamp": 1234567890.0,
        "message_id": "test"
    }

    encoded = encode_message(data)
    decoded = decode_message(encoded)

    assert decoded["content"] == "你好世界 🌍"


def test_encode_message_too_large():
    """Test that oversized messages are rejected."""
    huge_content = "A" * (MAX_MESSAGE_SIZE + 1000)
    data = {
        "type": "text",
        "content": huge_content,
        "timestamp": 123.0,
        "message_id": "test"
    }

    with pytest.raises(MessageTooLargeError):
        encode_message(data)


def test_decode_invalid_json():
    """Test decoding malformed JSON."""
    # Valid length prefix, but invalid JSON payload
    invalid_data = b'\x00\x00\x00\x0c{not: json}'

    with pytest.raises(InvalidMessageFormat):
        decode_message(invalid_data)


def test_decode_data_too_short():
    """Test decoding data shorter than length prefix."""
    # Only 2 bytes (need at least 4 for length)
    short_data = b'\x00\x00'

    with pytest.raises(InvalidMessageFormat):
        decode_message(short_data)


def test_encode_nested_json():
    """Test encoding complex nested JSON structures."""
    data = {
        "type": "json",
        "content": {
            "nested": {
                "deeply": {
                    "value": 42,
                    "list": [1, 2, 3]
                }
            }
        },
        "timestamp": 123.0,
        "message_id": "test"
    }

    encoded = encode_message(data)
    decoded = decode_message(encoded)

    assert decoded["content"]["nested"]["deeply"]["value"] == 42
    assert decoded["content"]["nested"]["deeply"]["list"] == [1, 2, 3]
