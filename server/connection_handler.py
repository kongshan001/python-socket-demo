"""Connection handler for individual client connections."""

import socket
import logging
import threading
import time
from typing import Optional

from common.protocol import receive_message, send_message
from common.message import Message, create_error_message
from common.exceptions import (
    InvalidMessageFormat,
    MessageTooLargeError,
    ConnectionLostError
)


logger = logging.getLogger(__name__)


class ConnectionHandler:
    """
    Handles communication with a single client connection.

    Each client connection runs in its own thread.
    """

    def __init__(self, client_socket: socket.socket, client_address: tuple):
        """
        Initialize connection handler.

        Args:
            client_socket: Socket object for this connection
            client_address: (host, port) tuple of client
        """
        self.socket = client_socket
        self.address = client_address
        self.is_active = True
        self.last_activity = time.time()

    def run(self) -> None:
        """
        Main connection handling loop.

        Receives messages, processes them, and sends responses.
        Runs until connection is closed or error occurs.
        """
        logger.info(f"[ConnectionHandler] Handling connection from {self.address}")

        try:
            while self.is_active:
                # Receive message from client
                try:
                    data = receive_message(self.socket)
                    self.last_activity = time.time()
                    logger.debug(f"[ConnectionHandler] Received from {self.address}: {data}")

                    # Process message and get response
                    response = self._process_message(data)

                    # Send response
                    if response:
                        send_message(self.socket, response.to_dict())
                        logger.debug(f"[ConnectionHandler] Sent to {self.address}: {response.to_dict()}")

                except (InvalidMessageFormat, MessageTooLargeError) as e:
                    logger.warning(f"[ConnectionHandler] Protocol error from {self.address}: {e}")
                    # Send error response
                    error_msg = create_error_message(
                        code=type(e).__name__,
                        message=str(e)
                    )
                    try:
                        send_message(self.socket, error_msg.to_dict())
                    except:
                        pass
                    # Close connection on protocol errors
                    break

                except ConnectionError as e:
                    logger.info(f"[ConnectionHandler] Connection lost from {self.address}: {e}")
                    break

                except Exception as e:
                    logger.error(f"[ConnectionHandler] Unexpected error: {e}", exc_info=True)
                    break

        finally:
            self.close()

    def _process_message(self, data: dict) -> Optional[Message]:
        """
        Process a received message and generate response.

        Args:
            data: Decoded message dictionary

        Returns:
            Response Message, or None if no response needed

        Raises:
            InvalidMessageFormat: If message validation fails
        """
        try:
            # Parse message
            message = Message.from_dict(data)
            message.validate()

            # Handle different message types
            if message.type == "text":
                # Echo text messages
                return Message(
                    type="text",
                    content=f"Echo: {message.content}"
                )

            elif message.type == "json":
                # Echo JSON messages with success wrapper
                return Message(
                    type="json",
                    content={
                        "status": "success",
                        "echo": message.content
                    }
                )

            elif message.type == "ping":
                # Respond to heartbeat
                return Message(type="pong", content="")

            elif message.type == "pong":
                # Heartbeat response received
                self.last_activity = time.time()
                return None

            else:
                # Unknown message type
                return create_error_message(
                    code="INVALID_TYPE",
                    message=f"Unknown message type: {message.type}"
                )

        except ValueError as e:
            # Message validation failed
            raise InvalidMessageFormat(str(e))

    def close(self) -> None:
        """
        Close the connection and clean up resources.
        """
        self.is_active = False
        try:
            self.socket.close()
            logger.info(f"[ConnectionHandler] Connection closed: {self.address}")
        except:
            pass
