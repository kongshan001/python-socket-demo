"""Main socket client implementation."""

import socket
import logging
import time
import sys
from typing import Optional

from client.config import ClientConfig
from common.protocol import receive_message, send_message
from common.message import Message, create_text_message, create_json_message
from common.exceptions import (
    ServerUnavailableError,
    ConnectionLostError,
    TimeoutError as SocketTimeoutError
)


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

logger = logging.getLogger(__name__)


class SocketClient:
    """
    Socket client for connecting to and communicating with the server.
    """

    def __init__(self, config: ClientConfig):
        """
        Initialize socket client.

        Args:
            config: Client configuration
        """
        self.config = config
        self.config.validate()

        self.socket: Optional[socket.socket] = None
        self.is_connected = False

    def connect(self) -> None:
        """
        Connect to the server with retry logic.

        Raises:
            ServerUnavailableError: If connection fails after all retries
        """
        attempts = 0
        max_attempts = self.config.retry_attempts + 1  # +1 for initial attempt

        while attempts < max_attempts:
            try:
                logger.info(
                    f"[Client] Connecting to "
                    f"{self.config.server_host}:{self.config.server_port}..."
                )

                success = self._attempt_connection()

                if success:
                    self.is_connected = True
                    logger.info("[Client] Connected successfully!")
                    return

            except (ConnectionRefusedError, socket.timeout, OSError) as e:
                attempts += 1
                if attempts < max_attempts:
                    logger.warning(
                        f"[Client] Connection attempt {attempts}/{max_attempts} failed: {e}"
                    )
                    logger.info(f"[Client] Retrying in {self.config.retry_delay} seconds...")
                    time.sleep(self.config.retry_delay)
                else:
                    logger.error(f"[Client] Connection failed after {attempts} attempts")
                    raise ServerUnavailableError(
                        self.config.server_host,
                        self.config.server_port,
                        f"Failed to connect after {attempts} attempts"
                    )

    def _attempt_connection(self) -> bool:
        """
        Attempt a single connection to the server.

        Returns:
            True if connection successful, False otherwise

        Raises:
            ConnectionRefusedError: If server refuses connection
            socket.timeout: If connection times out
        """
        # Create socket
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        # Set timeout
        self.socket.settimeout(self.config.connection_timeout)

        # Connect
        self.socket.connect((self.config.server_host, self.config.server_port))

        return True

    def send_text_message(self, content: str) -> None:
        """
        Send a text message to the server.

        Args:
            content: Text content to send

        Raises:
            ValueError: If content is empty
            ConnectionLostError: If not connected or connection lost
        """
        if not content:
            raise ValueError("Message content cannot be empty")

        if not self.is_connected or not self.socket:
            raise ConnectionLostError("Not connected to server")

        message = create_text_message(content)
        try:
            send_message(self.socket, message.to_dict())
            logger.debug(f"[Client] Sent: {message.to_dict()}")
        except OSError as e:
            self.is_connected = False
            raise ConnectionLostError(f"Failed to send message: {e}")

    def send_json_message(self, content: dict) -> None:
        """
        Send a JSON message to the server.

        Args:
            content: Dictionary content to send

        Raises:
            ConnectionLostError: If not connected or connection lost
        """
        if not self.is_connected or not self.socket:
            raise ConnectionLostError("Not connected to server")

        message = create_json_message(content)
        try:
            send_message(self.socket, message.to_dict())
            logger.debug(f"[Client] Sent JSON: {message.to_dict()}")
        except OSError as e:
            self.is_connected = False
            raise ConnectionLostError(f"Failed to send message: {e}")

    def receive_message(self) -> Message:
        """
        Receive a message from the server.

        Returns:
            Received Message object

        Raises:
            ConnectionLostError: If connection lost
            SocketTimeoutError: If receive times out
        """
        if not self.is_connected or not self.socket:
            raise ConnectionLostError("Not connected to server")

        try:
            data = receive_message(self.socket)
            logger.debug(f"[Client] Received: {data}")
            return Message.from_dict(data)

        except socket.timeout:
            raise SocketTimeoutError("receive", self.config.connection_timeout)

        except (ConnectionError, OSError) as e:
            self.is_connected = False
            raise ConnectionLostError(f"Connection lost: {e}")

    def disconnect(self) -> None:
        """
        Disconnect from the server and clean up resources.
        """
        self.is_connected = False

        if self.socket:
            try:
                self.socket.close()
                logger.info("[Client] Disconnected")
            except:
                pass
            self.socket = None

    def interactive_loop(self) -> None:
        """
        Run an interactive message loop for the user.

        User can type messages and receive responses.
        Type 'exit' or 'quit' to disconnect.
        """
        print("\n=== Socket Client Connected ===")
        print("Type your message and press Enter to send.")
        print("Type 'exit' or 'quit' to disconnect.\n")

        try:
            while self.is_connected:
                try:
                    # Get user input
                    user_input = input("> ").strip()

                    if not user_input:
                        continue

                    # Check for exit command
                    if user_input.lower() in ("exit", "quit"):
                        print("[Client] Disconnecting...")
                        break

                    # Send message
                    self.send_text_message(user_input)

                    # Receive response
                    response = self.receive_message()

                    # Display response
                    if response.type == "text":
                        print(f"[Server Echo]: {response.content}")
                    elif response.type == "json":
                        print(f"[Server JSON]: {response.content}")
                    elif response.type == "error":
                        print(f"[Server Error]: {response.content}")

                except ConnectionLostError as e:
                    print(f"\n[Error] {e}")
                    print("[Client] Connection lost. Exiting...")
                    break

                except KeyboardInterrupt:
                    print("\n[Client] Interrupted by user")
                    break

                except Exception as e:
                    logger.error(f"[Client] Error in interactive loop: {e}", exc_info=True)
                    print(f"[Error] {e}")

        finally:
            self.disconnect()


def main():
    """
    Main entry point for running the client.
    """
    # Load configuration from environment
    config = ClientConfig.from_env()

    # Create client
    client = SocketClient(config)

    try:
        # Connect to server
        client.connect()

        # Run interactive loop
        client.interactive_loop()

    except ServerUnavailableError as e:
        logger.error(f"[Client] Cannot connect to server: {e}")
        sys.exit(1)

    except KeyboardInterrupt:
        logger.info("[Client] Interrupted by user")
        client.disconnect()

    except Exception as e:
        logger.error(f"[Client] Fatal error: {e}", exc_info=True)
        client.disconnect()
        sys.exit(1)


if __name__ == "__main__":
    main()
