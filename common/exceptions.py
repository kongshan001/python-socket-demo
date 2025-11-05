"""Custom exceptions for Socket Demo application."""


class SocketDemoException(Exception):
    """Base exception for all Socket Demo errors."""
    pass


class ConnectionError(SocketDemoException):
    """Base exception for connection-related errors."""
    pass


class ServerUnavailableError(ConnectionError):
    """Raised when server is not reachable."""

    def __init__(self, host: str, port: int, message: str = ""):
        self.host = host
        self.port = port
        default_msg = f"Server unavailable at {host}:{port}"
        super().__init__(message or default_msg)


class ConnectionLostError(ConnectionError):
    """Raised when connection is unexpectedly lost."""

    def __init__(self, message: str = "Connection lost"):
        super().__init__(message)


class ProtocolError(SocketDemoException):
    """Base exception for protocol-related errors."""
    pass


class InvalidMessageFormat(ProtocolError):
    """Raised when message format is invalid."""

    def __init__(self, message: str = "Invalid message format"):
        super().__init__(message)


class MessageTooLargeError(ProtocolError):
    """Raised when message exceeds size limit."""

    def __init__(self, size: int, limit: int):
        self.size = size
        self.limit = limit
        super().__init__(
            f"Message size {size} bytes exceeds limit of {limit} bytes"
        )


class TimeoutError(SocketDemoException):
    """Raised when operation exceeds timeout."""

    def __init__(self, operation: str, timeout: float):
        self.operation = operation
        self.timeout = timeout
        super().__init__(
            f"Operation '{operation}' timed out after {timeout} seconds"
        )
