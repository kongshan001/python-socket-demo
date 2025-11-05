"""Client configuration."""

import os
from dataclasses import dataclass


@dataclass
class ClientConfig:
    """
    Configuration for socket client.

    Attributes:
        server_host: Server IP address or hostname
        server_port: Server port number
        connection_timeout: Timeout for connection attempt in seconds
        retry_attempts: Number of connection retry attempts
        retry_delay: Delay between retry attempts in seconds
        buffer_size: Socket receive buffer size
    """
    server_host: str = "localhost"
    server_port: int = 8888
    connection_timeout: float = 10.0
    retry_attempts: int = 3
    retry_delay: float = 2.0
    buffer_size: int = 4096

    @classmethod
    def from_env(cls) -> 'ClientConfig':
        """
        Create configuration from environment variables.

        Environment variables:
            SERVER_HOST: Server address (default: "localhost")
            SERVER_PORT: Server port (default: 8888)
            CONN_TIMEOUT: Connection timeout (default: 10.0)
            RETRY_ATTEMPTS: Retry attempts (default: 3)
            RETRY_DELAY: Retry delay (default: 2.0)

        Returns:
            ClientConfig instance

        Example:
            >>> import os
            >>> os.environ["SERVER_PORT"] = "9000"
            >>> config = ClientConfig.from_env()
            >>> config.server_port
            9000
        """
        return cls(
            server_host=os.getenv("SERVER_HOST", "localhost"),
            server_port=int(os.getenv("SERVER_PORT", "8888")),
            connection_timeout=float(os.getenv("CONN_TIMEOUT", "10.0")),
            retry_attempts=int(os.getenv("RETRY_ATTEMPTS", "3")),
            retry_delay=float(os.getenv("RETRY_DELAY", "2.0")),
            buffer_size=int(os.getenv("BUFFER_SIZE", "4096"))
        )

    def validate(self) -> None:
        """
        Validate configuration values.

        Raises:
            ValueError: If any configuration value is invalid

        Example:
            >>> config = ClientConfig(server_port=70000)
            >>> config.validate()
            Traceback (most recent call last):
                ...
            ValueError: server_port must be between 1 and 65535
        """
        if not (1 <= self.server_port <= 65535):
            raise ValueError("server_port must be between 1 and 65535")

        if self.connection_timeout <= 0:
            raise ValueError("connection_timeout must be positive")

        if self.retry_attempts < 0:
            raise ValueError("retry_attempts must be non-negative")

        if self.retry_delay < 0:
            raise ValueError("retry_delay must be non-negative")

        if self.buffer_size <= 0:
            raise ValueError("buffer_size must be positive")
