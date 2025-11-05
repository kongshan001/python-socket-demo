"""Basic echo example - demonstrates simple client-server communication."""

import sys
import os
import time
import threading

# Add parent directory to path to import modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from server.config import ServerConfig
from server.socket_server import SocketServer
from client.config import ClientConfig
from client.socket_client import SocketClient


def run_server():
    """Run server in background thread."""
    config = ServerConfig(port=9999)  # Use non-standard port for testing
    server = SocketServer(config, setup_signals=False)  # Disable signals in thread
    try:
        server.start()
    except:
        pass


def main():
    """Run basic echo demonstration."""
    print("=== Basic Echo Example ===\n")

    # Start server in background
    print("1. Starting server on port 9999...")
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    time.sleep(1)  # Give server time to start

    # Create client
    print("2. Creating client...")
    config = ClientConfig(server_port=9999, retry_attempts=1)
    client = SocketClient(config)

    try:
        # Connect
        print("3. Connecting to server...")
        client.connect()
        print("   ✓ Connected!\n")

        # Send messages
        messages = ["Hello, Server!", "How are you?", "Goodbye!"]

        for i, msg in enumerate(messages, 1):
            print(f"4.{i} Sending: '{msg}'")
            client.send_text_message(msg)

            response = client.receive_message()
            print(f"    Received: '{response.content}'\n")

        print("✓ Demo completed successfully!")

    except Exception as e:
        print(f"✗ Error: {e}")

    finally:
        client.disconnect()
        print("\n5. Client disconnected")


if __name__ == "__main__":
    main()
