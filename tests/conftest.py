"""Pytest configuration and shared fixtures."""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
import time
from common.message import Message


@pytest.fixture
def sample_message():
    """Return a valid sample Message instance."""
    return Message(
        type="text",
        content="Hello, World!",
        timestamp=time.time(),
        message_id="test-uuid-123"
    )


@pytest.fixture
def sample_json_payload():
    """Return a sample JSON payload dictionary."""
    return {
        "action": "echo",
        "data": {
            "key": "value",
            "number": 42
        }
    }


@pytest.fixture
def invalid_message_data():
    """Return malformed message data for testing validation."""
    return {
        "type": "invalid_type",
        "content": None,
        "timestamp": -1,
        "message_id": ""
    }
