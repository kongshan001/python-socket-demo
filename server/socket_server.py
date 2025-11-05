"""Main socket server implementation."""

import socket
import logging
import threading
import signal
import sys
from typing import List

from server.config import ServerConfig
from server.connection_handler import ConnectionHandler


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

logger = logging.getLogger(__name__)


class SocketServer:
    """
    Main socket server that accepts and manages client connections.
    """

    def __init__(self, config: ServerConfig, setup_signals: bool = True):
        """
        Initialize socket server.

        Args:
            config: Server configuration
            setup_signals: Whether to setup signal handlers (only works in main thread)
        """
        self.config = config
        self.config.validate()

        self.server_socket: socket.socket = None
        self.is_running = False
        self.connections: List[ConnectionHandler] = []
        self.connections_lock = threading.Lock()

        # Setup signal handlers for graceful shutdown (only in main thread)
        if setup_signals:
            try:
                signal.signal(signal.SIGINT, self._signal_handler)
                signal.signal(signal.SIGTERM, self._signal_handler)
            except ValueError:
                # Not in main thread, skip signal handlers
                pass

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals (SIGINT/SIGTERM)."""
        logger.info(f"[Server] Received signal {signum}, shutting down...")
        self.stop()
        sys.exit(0)

    def _setup_socket(self) -> socket.socket:
        """
        Create and configure server socket.

        Returns:
            Configured socket object

        Raises:
            OSError: If socket cannot be created or configured
        """
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        # Enable address reuse to avoid "Address already in use" errors
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        # Set timeout for accept() to allow periodic checking of is_running
        sock.settimeout(1.0)

        return sock

    def start(self) -> None:
        """
        Start the server and begin accepting connections.

        Raises:
            OSError: If server cannot bind to the specified address/port
        """
        try:
            # Create and configure socket
            self.server_socket = self._setup_socket()

            # Bind to address
            self.server_socket.bind((self.config.host, self.config.port))

            # Start listening
            self.server_socket.listen(self.config.max_connections)

            self.is_running = True
            logger.info(
                f"[Server] Starting server on {self.config.host}:{self.config.port}"
            )
            logger.info(
                f"[Server] Server listening, ready for connections "
                f"(max: {self.config.max_connections})"
            )

            # Accept connections loop
            self._accept_connections()

        except OSError as e:
            logger.error(f"[Server] Failed to start server: {e}")
            raise

    def _accept_connections(self) -> None:
        """
        Main loop to accept incoming client connections.

        Each accepted connection is handled in a separate thread.
        """
        while self.is_running:
            try:
                # Accept connection (with timeout for periodic checking)
                client_socket, client_address = self.server_socket.accept()

                # Check connection limit
                with self.connections_lock:
                    active_count = len([c for c in self.connections if c.is_active])
                    if active_count >= self.config.max_connections:
                        logger.warning(
                            f"[Server] Max connections reached, "
                            f"rejecting {client_address}"
                        )
                        client_socket.close()
                        continue

                logger.info(f"[Server] Client connected from {client_address}")

                # Create connection handler
                handler = ConnectionHandler(client_socket, client_address)

                # Add to connections list
                with self.connections_lock:
                    self.connections.append(handler)

                # Start handler in new thread
                thread = threading.Thread(
                    target=handler.run,
                    daemon=True,
                    name=f"Handler-{client_address}"
                )
                thread.start()

            except socket.timeout:
                # Timeout is expected, just continue
                continue

            except OSError as e:
                if self.is_running:
                    logger.error(f"[Server] Error accepting connection: {e}")
                break

    def stop(self) -> None:
        """
        Stop the server and close all connections gracefully.
        """
        logger.info("[Server] Stopping server...")
        self.is_running = False

        # Close all client connections
        with self.connections_lock:
            for handler in self.connections:
                handler.close()
            self.connections.clear()

        # Close server socket
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass

        logger.info("[Server] Server stopped")


def main():
    """
    Main entry point for running the server.
    """
    # Load configuration from environment
    config = ServerConfig.from_env()

    # Create and start server
    server = SocketServer(config)

    try:
        server.start()
    except KeyboardInterrupt:
        logger.info("[Server] Interrupted by user")
        server.stop()
    except Exception as e:
        logger.error(f"[Server] Fatal error: {e}", exc_info=True)
        server.stop()
        sys.exit(1)


if __name__ == "__main__":
    main()
