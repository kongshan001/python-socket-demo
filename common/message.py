"""Message data structures."""

import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, Union, Literal


MessageType = Literal["text", "json", "ping", "pong", "error"]


@dataclass(frozen=True)
class Message:
    """
    Represents a single message in the socket communication protocol.

    Attributes:
        type: Message type (text, json, ping, pong, error)
        content: Message payload (string for text, dict for json/error)
        timestamp: Unix timestamp when message was created
        message_id: Unique identifier (UUID4)
    """
    type: MessageType
    content: Union[str, Dict[str, Any]]
    timestamp: float = field(default_factory=time.time)
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert message to dictionary for serialization.

        Returns:
            Dictionary representation of message

        Example:
            >>> msg = Message(type="text", content="Hello")
            >>> d = msg.to_dict()
            >>> d["type"]
            'text'
        """
        return {
            "type": self.type,
            "content": self.content,
            "timestamp": self.timestamp,
            "message_id": self.message_id
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Message':
        """
        Create message from dictionary.

        Args:
            data: Dictionary with message fields

        Returns:
            Message instance

        Raises:
            ValueError: If required fields are missing or invalid

        Example:
            >>> data = {"type": "text", "content": "Hi",
            ...         "timestamp": 1234567890.0,
            ...         "message_id": "uuid-here"}
            >>> msg = Message.from_dict(data)
            >>> msg.content
            'Hi'
        """
        required_fields = {"type", "content", "timestamp", "message_id"}
        if not required_fields.issubset(data.keys()):
            missing = required_fields - set(data.keys())
            raise ValueError(f"Missing required fields: {missing}")

        return cls(
            type=data["type"],
            content=data["content"],
            timestamp=data["timestamp"],
            message_id=data["message_id"]
        )

    def validate(self) -> None:
        """
        Validate message format.

        Raises:
            ValueError: If message is invalid

        Example:
            >>> msg = Message(type="text", content="Valid")
            >>> msg.validate()  # No exception = valid
        """
        valid_types = {"text", "json", "ping", "pong", "error"}
        if self.type not in valid_types:
            raise ValueError(
                f"Invalid message type: {self.type}. "
                f"Must be one of {valid_types}"
            )

        if self.content is None:
            raise ValueError("Content cannot be None")

        if self.type == "text":
            if not isinstance(self.content, str):
                raise ValueError("Text message content must be string")
            if len(self.content) == 0:
                raise ValueError("Text message content cannot be empty")

        elif self.type in ("json", "error"):
            if not isinstance(self.content, dict):
                raise ValueError(
                    f"{self.type.title()} message content must be dict"
                )

        elif self.type in ("ping", "pong"):
            # Heartbeat messages can have empty content
            pass

        if self.timestamp <= 0:
            raise ValueError("Timestamp must be positive")


def create_text_message(content: str) -> Message:
    """
    Create a text message.

    Args:
        content: Text content

    Returns:
        Message instance

    Example:
        >>> msg = create_text_message("Hello, World!")
        >>> msg.type
        'text'
    """
    return Message(type="text", content=content)


def create_json_message(content: Dict[str, Any]) -> Message:
    """
    Create a JSON message.

    Args:
        content: Dictionary content

    Returns:
        Message instance

    Example:
        >>> msg = create_json_message({"action": "echo", "data": 42})
        >>> msg.type
        'json'
    """
    return Message(type="json", content=content)


def create_ping_message() -> Message:
    """
    Create a heartbeat ping message.

    Returns:
        Message instance
    """
    return Message(type="ping", content="")


def create_pong_message() -> Message:
    """
    Create a heartbeat pong response message.

    Returns:
        Message instance
    """
    return Message(type="pong", content="")


def create_error_message(code: str, message: str,
                        details: Dict[str, Any] = None) -> Message:
    """
    Create an error message.

    Args:
        code: Error code (e.g., "INVALID_FORMAT")
        message: Human-readable error message
        details: Optional additional error details

    Returns:
        Message instance

    Example:
        >>> msg = create_error_message(
        ...     "MESSAGE_TOO_LARGE",
        ...     "Message exceeds limit",
        ...     {"limit": 1048576, "actual": 2000000}
        ... )
        >>> msg.content["code"]
        'MESSAGE_TOO_LARGE'
    """
    content = {
        "code": code,
        "message": message,
        "details": details or {}
    }
    return Message(type="error", content=content)
