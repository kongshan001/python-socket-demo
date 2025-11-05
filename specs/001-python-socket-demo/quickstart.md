# Quick Start Guide

**Feature**: Python Socket 前后端分离架构 Demo
**Last Updated**: 2025-10-30

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Terminal/Command Prompt

## Installation

### 1. Clone or Download Project

```bash
git clone <repository-url>
cd socket_demo
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

**Dependencies**:
- `pytest` - Testing framework
- `pytest-cov` - Coverage reporting

**Note**: The project uses only Python standard library for core functionality.

---

## Running the Demo

### Option 1: Basic Echo Server (Quickest Start)

**Terminal 1 - Start Server**:
```bash
python -m server.socket_server
```

Expected output:
```
[2025-10-30 10:00:00] [INFO] [Server] Starting server on 0.0.0.0:8888
[2025-10-30 10:00:00] [INFO] [Server] Server listening, ready for connections
```

**Terminal 2 - Start Client**:
```bash
python -m client.socket_client
```

Expected output:
```
[2025-10-30 10:00:01] [INFO] [Client] Connecting to localhost:8888...
[2025-10-30 10:00:01] [INFO] [Client] Connected successfully!
>
```

**Interact**:
```
> Hello, Server!
[Server Echo]: Hello, Server!
> How are you?
[Server Echo]: How are you?
> exit
[Client] Disconnected.
```

---

### Option 2: Custom Configuration

**Server with custom port**:
```bash
export SERVER_PORT=9000
python -m server.socket_server
```

**Client connecting to custom port**:
```bash
export SERVER_PORT=9000
python -m client.socket_client
```

**All available environment variables**:

Server:
- `SERVER_HOST` - IP to bind (default: "0.0.0.0")
- `SERVER_PORT` - Port to listen (default: 8888)
- `MAX_CONNECTIONS` - Max concurrent clients (default: 10)
- `MESSAGE_SIZE_LIMIT` - Max message bytes (default: 1048576)
- `HEARTBEAT_INTERVAL` - Seconds between heartbeats (default: 30)

Client:
- `SERVER_HOST` - Server IP (default: "localhost")
- `SERVER_PORT` - Server port (default: 8888)
- `CONN_TIMEOUT` - Connection timeout seconds (default: 10)
- `RETRY_ATTEMPTS` - Connection retry count (default: 3)
- `RETRY_DELAY` - Seconds between retries (default: 2)

---

## Testing Multiple Clients

**Terminal 1 - Server**:
```bash
python -m server.socket_server
```

**Terminal 2-4 - Three Clients**:
```bash
# Terminal 2
python -m client.socket_client

# Terminal 3
python -m client.socket_client

# Terminal 4
python -m client.socket_client
```

Send messages from each client and observe:
- Each client gets its own echo responses
- Server logs show all connections
- Clients don't interfere with each other

---

## Running Tests

### Run All Tests

```bash
pytest
```

### Run with Coverage

```bash
pytest --cov=server --cov=client --cov=common --cov-report=term-missing
```

Expected output:
```
==================== test session starts ====================
collected 25 items

tests/unit/test_protocol.py ........           [ 32%]
tests/unit/test_message.py ......              [ 56%]
tests/unit/test_server.py .....                [ 76%]
tests/unit/test_client.py .....                [ 96%]
tests/integration/test_connection.py .         [100%]

----------- coverage: platform darwin, python 3.11 -----------
Name                              Stmts   Miss  Cover
-----------------------------------------------------
common/__init__.py                    0      0   100%
common/protocol.py                   45      2    96%
common/message.py                    32      1    97%
server/socket_server.py              89      5    94%
client/socket_client.py              78      4    95%
-----------------------------------------------------
TOTAL                               244     12    95%
==================== 25 passed in 2.45s ====================
```

### Run Specific Test Categories

```bash
# Unit tests only
pytest tests/unit/

# Integration tests only
pytest tests/integration/

# Specific test file
pytest tests/unit/test_protocol.py

# Specific test function
pytest tests/unit/test_protocol.py::test_encode_message
```

---

## Example Usage Scripts

### Basic Text Echo

```bash
python docs/examples/basic_echo.py
```

This script:
1. Starts a server in the background
2. Connects a client
3. Sends "Hello, World!"
4. Receives and prints echo
5. Cleans up

### JSON Data Exchange

```bash
python docs/examples/json_exchange.py
```

This script demonstrates:
1. Sending structured JSON data
2. Server processing JSON
3. Receiving JSON response

### Multiple Concurrent Clients

```bash
python docs/examples/multiple_clients.py
```

This script:
1. Starts server
2. Creates 5 client threads
3. Each sends 10 messages
4. Verifies no message interference

---

## Troubleshooting

### Issue: "Address already in use"

**Cause**: Previous server instance didn't close properly

**Solution**:
```bash
# Find process using port 8888
lsof -ti:8888  # macOS/Linux
netstat -ano | findstr :8888  # Windows

# Kill the process
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows

# Or use a different port
export SERVER_PORT=9000
```

---

### Issue: "Connection refused"

**Cause**: Server not running or firewall blocking

**Solution**:
1. Verify server is running: `ps aux | grep socket_server`
2. Check firewall settings
3. Try with localhost explicitly: `export SERVER_HOST=127.0.0.1`

---

### Issue: "Module not found"

**Cause**: Not running from project root or wrong Python environment

**Solution**:
```bash
# Ensure you're in project root
pwd  # should show .../socket_demo

# Verify Python version
python --version  # should be 3.8+

# Reinstall dependencies
pip install -r requirements.txt

# Run with explicit module syntax
python -m server.socket_server
```

---

### Issue: Client hangs after connecting

**Cause**: Server crashed or network issue

**Solution**:
1. Check server terminal for error messages
2. Try Ctrl+C to interrupt client
3. Restart both server and client
4. Check network connectivity: `ping localhost`

---

## Next Steps

### Explore the Code

- `server/socket_server.py` - Server implementation
- `client/socket_client.py` - Client implementation
- `common/protocol.py` - Protocol encoding/decoding
- `tests/` - Comprehensive test suite

### Modify the Demo

1. **Change echo behavior**: Edit `server/socket_server.py` message handler
2. **Add new message types**: Extend `common/protocol.py`
3. **Implement new features**: Follow the test-driven development approach
4. **Improve concurrency**: Try asyncio version (see `docs/asyncio_version.md`)

### Read Documentation

- `docs/protocol.md` - Detailed protocol specification
- `docs/architecture.md` - System architecture overview
- `contracts/socket-protocol.md` - API contract definitions
- `data-model.md` - Data structures and entities

---

## Performance Tips

### For Development/Testing

- Use localhost connections (fastest)
- Start with single client before testing concurrency
- Enable DEBUG logging: `export LOG_LEVEL=DEBUG`

### For Demo/Presentation

- Use larger heartbeat interval to reduce noise: `export HEARTBEAT_INTERVAL=60`
- Clear terminal before starting for clean output
- Prepare example messages in advance

### For Learning

- Read the test files - they demonstrate all features
- Try breaking things deliberately to see error handling
- Modify protocol to understand how it works
- Compare threading vs asyncio approaches

---

## Getting Help

1. **Read the error message** - they're designed to be helpful
2. **Check the logs** - both server and client log their operations
3. **Review the tests** - they show expected behavior
4. **Examine the contracts** - they define the protocol precisely

---

## Shutdown

### Graceful Shutdown

**Client**: Type `exit` or `quit`, or press Ctrl+C

**Server**: Press Ctrl+C (sends SIGINT, triggers graceful shutdown)

The server will:
1. Stop accepting new connections
2. Send disconnect messages to active clients
3. Close all sockets
4. Exit cleanly

### Force Kill (Not Recommended)

```bash
kill -9 <PID>  # May leave sockets in TIME_WAIT
```

---

## What's Next?

After successfully running the basic demo:

1. ✅ Complete Phase 2: Run `/speckit.tasks` to generate implementation tasks
2. ✅ Complete Phase 3: Run `/speckit.implement` to execute the implementation
3. 🎯 Start building - follow the generated task list!

**Pro Tip**: Commit after each successful task completion to maintain a clean history.
