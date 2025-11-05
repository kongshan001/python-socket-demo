"""Protocol encoding and decoding for socket communication."""

import struct
import json
from typing import Dict, Any

from common.exceptions import InvalidMessageFormat, MessageTooLargeError


# Maximum message size: 1MB
MAX_MESSAGE_SIZE = 1048576


def encode_message(data: Dict[str, Any]) -> bytes:
    """
    Encode a message dictionary to wire format.

    Format: [4-byte length][JSON payload]
    Length is big-endian unsigned integer.

    Args:
        data: Dictionary to encode (must be JSON-serializable)

    Returns:
        Encoded bytes ready to send over socket

    Raises:
        MessageTooLargeError: If encoded message exceeds MAX_MESSAGE_SIZE
        InvalidMessageFormat: If data cannot be JSON-serialized

    Example:
        >>> data = {"type": "text", "content": "Hello"}
        >>> encoded = encode_message(data)
        >>> len(encoded) > 4
        True
    """
    try:
        # Serialize to JSON string
        json_str = json.dumps(data, ensure_ascii=False)
        # Encode to UTF-8 bytes
        payload = json_str.encode('utf-8')
    except (TypeError, ValueError) as e:
        raise InvalidMessageFormat(f"Cannot JSON-serialize data: {e}")

    # Check size limit
    if len(payload) > MAX_MESSAGE_SIZE:
        raise MessageTooLargeError(len(payload), MAX_MESSAGE_SIZE)

    # Pack length as 4-byte big-endian integer
    length_prefix = struct.pack('>I', len(payload))

    return length_prefix + payload


def decode_message(data: bytes) -> Dict[str, Any]:
    """
    Decode a message from wire format.

    Args:
        data: Raw bytes from socket (must be at least 4 bytes)

    Returns:
        Decoded message dictionary

    Raises:
        InvalidMessageFormat: If data is malformed or not valid JSON
        MessageTooLargeError: If declared length exceeds MAX_MESSAGE_SIZE

    Example:
        >>> encoded = encode_message({"type": "text", "content": "Hi"})
        >>> decoded = decode_message(encoded)
        >>> decoded["content"]
        'Hi'
    """
    if len(data) < 4:
        raise InvalidMessageFormat(
            f"Data too short: {len(data)} bytes, need at least 4"
        )

    # Unpack length from first 4 bytes
    length = struct.unpack('>I', data[:4])[0]

    # Check size limit
    if length > MAX_MESSAGE_SIZE:
        raise MessageTooLargeError(length, MAX_MESSAGE_SIZE)

    # Extract payload
    payload = data[4:4+length]

    if len(payload) != length:
        raise InvalidMessageFormat(
            f"Incomplete message: expected {length} bytes, got {len(payload)}"
        )

    try:
        # Decode UTF-8 and parse JSON
        json_str = payload.decode('utf-8')
        return json.loads(json_str)
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise InvalidMessageFormat(f"Cannot decode message: {e}")


def read_exact(sock, num_bytes: int) -> bytes:
    """
    Read exactly num_bytes from socket.

    Handles incomplete reads by looping until all bytes received.

    Args:
        sock: Socket to read from
        num_bytes: Exact number of bytes to read

    Returns:
        Bytes read from socket

    Raises:
        ConnectionError: If connection closed before reading all bytes
    """
    data = b''
    while len(data) < num_bytes:
        chunk = sock.recv(num_bytes - len(data))
        if not chunk:
            raise ConnectionError(
                f"Connection closed after reading {len(data)}/{num_bytes} bytes"
            )
        data += chunk
    return data


def receive_message(sock) -> Dict[str, Any]:
    """
    Receive and decode a complete message from socket.

    Args:
        sock: Socket to read from

    Returns:
        Decoded message dictionary

    Raises:
        ConnectionError: If connection closed
        InvalidMessageFormat: If message is malformed
        MessageTooLargeError: If message exceeds size limit

    Example:
        >>> # Assuming sock is a connected socket
        >>> message = receive_message(sock)
        >>> print(message["type"])
    """
    # Read 4-byte length prefix
    length_data = read_exact(sock, 4)
    length = struct.unpack('>I', length_data)[0]

    # Check size limit before reading payload
    if length > MAX_MESSAGE_SIZE:
        raise MessageTooLargeError(length, MAX_MESSAGE_SIZE)

    # Read payload
    payload = read_exact(sock, length)

    # Decode and return
    try:
        json_str = payload.decode('utf-8')
        return json.loads(json_str)
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise InvalidMessageFormat(f"Cannot decode message: {e}")


def send_message(sock, data: Dict[str, Any]) -> None:
    """
    Encode and send a message over socket.

    Args:
        sock: Socket to send to
        data: Dictionary to send (must be JSON-serializable)

    Raises:
        MessageTooLargeError: If message exceeds size limit
        InvalidMessageFormat: If data cannot be JSON-serialized
        ConnectionError: If socket send fails

    Example:
        >>> # Assuming sock is a connected socket
        >>> send_message(sock, {"type": "text", "content": "Hello"})
    """
    encoded = encode_message(data)
    try:
        sock.sendall(encoded)
    except OSError as e:
        raise ConnectionError(f"Failed to send message: {e}")
