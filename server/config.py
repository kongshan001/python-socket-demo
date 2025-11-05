"""Server configuration."""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class ServerConfig:
    """
    Configuration for socket server.

    Attributes:
        host: IP address to bind to
        port: Port number to listen on
        max_connections: Maximum concurrent client connections
        message_size_limit: Maximum message size in bytes
        heartbeat_interval: Seconds between heartbeat checks
        heartbeat_timeout: Number of missed heartbeats before disconnect
        buffer_size: Socket receive buffer size
    """
    host: str = "0.0.0.0"
    port: int = 8888
    max_connections: int = 10
    message_size_limit: int = 1048576  # 1MB
    heartbeat_interval: float = 30.0
    heartbeat_timeout: int = 3
    buffer_size: int = 4096

    @classmethod
    def from_env(cls) -> 'ServerConfig':
        """
        Create configuration from environment variables.

        Environment variables:
            SERVER_HOST: Host to bind (default: "0.0.0.0")
            SERVER_PORT: Port to listen (default: 8888)
            MAX_CONNECTIONS: Max concurrent connections (default: 10)
            MESSAGE_SIZE_LIMIT: Max message bytes (default: 1048576)
            HEARTBEAT_INTERVAL: Heartbeat interval seconds (default: 30.0)

        Returns:
            ServerConfig instance with values from environment or defaults

        Example:
            >>> import os
            >>> os.environ["SERVER_PORT"] = "9000"
            >>> config = ServerConfig.from_env()
            >>> config.port
            9000
        """
        return cls(
            host=os.getenv("SERVER_HOST", "0.0.0.0"),
            port=int(os.getenv("SERVER_PORT", "8888")),
            max_connections=int(os.getenv("MAX_CONNECTIONS", "10")),
            message_size_limit=int(os.getenv("MESSAGE_SIZE_LIMIT", "1048576")),
            heartbeat_interval=float(os.getenv("HEARTBEAT_INTERVAL", "30.0")),
            heartbeat_timeout=int(os.getenv("HEARTBEAT_TIMEOUT", "3")),
            buffer_size=int(os.getenv("BUFFER_SIZE", "4096"))
        )

    def validate(self) -> None:
        """
        Validate configuration values.

        Raises:
            ValueError: If any configuration value is invalid

        Example:
            >>> config = ServerConfig(port=70000)
            >>> config.validate()
            Traceback (most recent call last):
                ...
            ValueError: Port must be between 1 and 65535
        """
        if not (1 <= self.port <= 65535):
            raise ValueError("Port must be between 1 and 65535")

        if self.max_connections <= 0:
            raise ValueError("max_connections must be positive")

        if self.message_size_limit <= 0 or self.message_size_limit > 10 * 1024 * 1024:
            raise ValueError(
                "message_size_limit must be between 1 and 10485760 (10MB)"
            )

        if self.heartbeat_interval <= 0:
            raise ValueError("heartbeat_interval must be positive")

        if self.heartbeat_timeout <= 0:
            raise ValueError("heartbeat_timeout must be positive")

        if self.buffer_size <= 0:
            raise ValueError("buffer_size must be positive")
