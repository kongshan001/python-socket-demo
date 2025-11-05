"""JSON exchange example - demonstrates structured data communication."""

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
    config = ServerConfig(port=9998)
    server = SocketServer(config, setup_signals=False)  # Disable signals in thread
    try:
        server.start()
    except:
        pass


def main():
    """Run JSON exchange demonstration."""
    print("=== JSON Exchange Example ===\n")

    # Start server
    print("1. Starting server on port 9998...")
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    time.sleep(1)

    # Create client
    print("2. Creating client...")
    config = ClientConfig(server_port=9998, retry_attempts=1)
    client = SocketClient(config)

    try:
        # Connect
        print("3. Connecting to server...")
        client.connect()
        print("   ✓ Connected!\n")

        # Send JSON messages
        test_data = [
            {
                "action": "echo",
                "data": {"message": "Hello", "number": 42}
            },
            {
                "action": "process",
                "items": ["item1", "item2", "item3"]
            },
            {
                "action": "nested",
                "payload": {
                    "level1": {
                        "level2": {
                            "value": "deep"
                        }
                    }
                }
            }
        ]

        for i, data in enumerate(test_data, 1):
            print(f"4.{i} Sending JSON:")
            print(f"    {data}")

            client.send_json_message(data)

            response = client.receive_message()
            print(f"    Received:")
            print(f"    {response.content}\n")

        print("✓ JSON demo completed successfully!")

    except Exception as e:
        print(f"✗ Error: {e}")

    finally:
        client.disconnect()
        print("\n5. Client disconnected")


if __name__ == "__main__":
    main()
