"""Unit tests for Message class."""

import pytest
import time
from common.message import (
    Message,
    create_text_message,
    create_json_message,
    create_ping_message,
    create_pong_message,
    create_error_message
)


def test_create_text_message():
    """Test creating a text message."""
    msg = create_text_message("Hello")

    assert msg.type == "text"
    assert msg.content == "Hello"
    assert msg.timestamp > 0
    assert len(msg.message_id) > 0


def test_create_json_message():
    """Test creating a JSON message."""
    data = {"key": "value", "number": 42}
    msg = create_json_message(data)

    assert msg.type == "json"
    assert msg.content == data
    assert msg.timestamp > 0


def test_create_ping_pong_messages():
    """Test creating heartbeat messages."""
    ping = create_ping_message()
    pong = create_pong_message()

    assert ping.type == "ping"
    assert pong.type == "pong"
    assert ping.content == ""
    assert pong.content == ""


def test_create_error_message():
    """Test creating error messages."""
    msg = create_error_message(
        code="TEST_ERROR",
        message="Something went wrong",
        details={"line": 42}
    )

    assert msg.type == "error"
    assert msg.content["code"] == "TEST_ERROR"
    assert msg.content["message"] == "Something went wrong"
    assert msg.content["details"]["line"] == 42


def test_message_to_dict():
    """Test converting message to dictionary."""
    msg = Message(
        type="text",
        content="Test",
        timestamp=123.456,
        message_id="test-id"
    )

    d = msg.to_dict()

    assert d["type"] == "text"
    assert d["content"] == "Test"
    assert d["timestamp"] == 123.456
    assert d["message_id"] == "test-id"


def test_message_from_dict():
    """Test creating message from dictionary."""
    data = {
        "type": "text",
        "content": "Test",
        "timestamp": 123.456,
        "message_id": "test-id"
    }

    msg = Message.from_dict(data)

    assert msg.type == "text"
    assert msg.content == "Test"
    assert msg.timestamp == 123.456
    assert msg.message_id == "test-id"


def test_message_from_dict_missing_fields():
    """Test that from_dict raises error for missing fields."""
    incomplete_data = {
        "type": "text",
        "content": "Test"
        # Missing timestamp and message_id
    }

    with pytest.raises(ValueError, match="Missing required fields"):
        Message.from_dict(incomplete_data)


def test_message_validate_invalid_type():
    """Test validation rejects invalid message type."""
    msg = Message(
        type="invalid",  # type: ignore
        content="Test",
        timestamp=123.0,
        message_id="test"
    )

    with pytest.raises(ValueError, match="Invalid message type"):
        msg.validate()


def test_message_validate_empty_text():
    """Test validation rejects empty text content."""
    msg = Message(
        type="text",
        content="",
        timestamp=123.0,
        message_id="test"
    )

    with pytest.raises(ValueError, match="cannot be empty"):
        msg.validate()


def test_message_validate_json_not_dict():
    """Test validation rejects non-dict JSON content."""
    msg = Message(
        type="json",
        content="not a dict",  # type: ignore
        timestamp=123.0,
        message_id="test"
    )

    with pytest.raises(ValueError, match="must be dict"):
        msg.validate()


def test_message_validate_negative_timestamp():
    """Test validation rejects negative timestamp."""
    msg = Message(
        type="text",
        content="Test",
        timestamp=-1.0,
        message_id="test"
    )

    with pytest.raises(ValueError, match="Timestamp must be positive"):
        msg.validate()


def test_message_round_trip():
    """Test converting message to dict and back."""
    original = create_text_message("Test message")

    # Convert to dict and back
    dict_repr = original.to_dict()
    reconstructed = Message.from_dict(dict_repr)

    assert reconstructed.type == original.type
    assert reconstructed.content == original.content
    assert reconstructed.timestamp == original.timestamp
    assert reconstructed.message_id == original.message_id
