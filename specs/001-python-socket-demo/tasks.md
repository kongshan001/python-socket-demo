# Implementation Tasks: Python Socket 前后端分离架构 Demo

**Feature Branch**: `001-python-socket-demo`
**Generated**: 2025-10-30
**Based on**: [plan.md](./plan.md), [spec.md](./spec.md), [data-model.md](./data-model.md)

## Overview

This document provides an actionable, dependency-ordered task list for implementing the Socket Demo feature. Tasks are organized by user story to enable independent, incremental implementation.

**Total Tasks**: 45
**Estimated Effort**: ~8-12 hours for complete implementation
**MVP Scope (US1-3)**: ~4-6 hours

---

## Implementation Strategy

### MVP-First Approach
1. Start with User Story 1 (P1): Server startup
2. Then User Story 2 (P1): Client connection
3. Then User Story 3 (P1): Text messaging
4. **Stop here for MVP** - you now have a working demo!
5. Add US4-6 as time permits

### Parallel Execution Opportunities
- Setup tasks (T001-T005) can mostly run in parallel
- Within each user story phase, tasks marked [P] are parallelizable
- Different user stories are independent once foundational phase is complete

---

## Dependencies & Execution Order

```
Phase 1 (Setup) → Phase 2 (Foundation) → Phase 3 (US1) → Phase 4 (US2) → Phase 5 (US3)
                                              ↓
                                         Phase 6 (US4) → Phase 7 (US5) → Phase 8 (US6)
                                              ↓
                                         Phase 9 (Polish)
```

**User Story Priorities** (from spec.md):
- P1 (MVP): US1, US2, US3 - Core functionality
- P2 (Enhancement): US4, US5 - JSON, concurrency
- P3 (Nice-to-have): US6 - Reconnection

---

## Phase 1: Project Setup

**Goal**: Initialize project structure and dependencies

- [ ] [T001] [P] Create project directory structure at repository root
  - server/, client/, common/, tests/unit/, tests/integration/, docs/, docs/examples/

- [ ] [T002] [P] Create requirements.txt with testing dependencies
  - Add: pytest>=7.4.0, pytest-cov>=4.1.0

- [ ] [T003] [P] Create setup.py for package configuration (optional but recommended)
  - Define package metadata, entry points for server/client

- [ ] [T004] [P] Create README.md with project overview
  - Include: description, features, quick start commands, architecture diagram

- [ ] [T005] [P] Create .gitignore for Python project
  - Add: __pycache__/, *.pyc, .pytest_cache/, .coverage, venv/, .env

**Independent Test**: Run `pytest` (should collect 0 tests but not error)

---

## Phase 2: Foundational Components

**Goal**: Implement shared protocol and common utilities

- [ ] [T006] Create common/__init__.py (empty module initializer)

- [ ] [T007] Implement common/exceptions.py - Custom exception hierarchy
  - Classes: SocketDemoException, ConnectionError, ProtocolError, TimeoutError
  - Each with appropriate __init__ and __str__ methods

- [ ] [T008] Implement common/protocol.py - Protocol encoding/decoding
  - Function: encode_message(data: dict) -> bytes (length-prefix + UTF-8 JSON)
  - Function: decode_message(data: bytes) -> dict (parse length + JSON)
  - Constant: MAX_MESSAGE_SIZE = 1048576 (1MB)

- [ ] [T009] Implement common/message.py - Message dataclass
  - Dataclass: Message with fields (type, content, timestamp, message_id)
  - Method: to_dict() -> dict
  - Method: from_dict(dict) -> Message
  - Method: validate() - Check message format

- [ ] [T010] Create tests/conftest.py - Pytest fixtures
  - Fixture: sample_message - Returns valid Message instance
  - Fixture: sample_json_payload - Returns dict for testing
  - Fixture: invalid_message_data - Returns malformed data

**Independent Test**: Run `pytest tests/unit/test_protocol.py tests/unit/test_message.py`

---

## Phase 3: User Story 1 - Server Startup (P1)

**Story Goal**: Enable developer to start a Socket server listening on a port

**Independent Test Criteria**:
- Server starts without errors
- Port 8888 shows LISTEN state in netstat
- Server logs "Server listening" message
- Can verify with: `lsof -i :8888` or `netstat -an | grep 8888`

### Implementation Tasks

- [ ] [T011] [US1] Create server/__init__.py

- [ ] [T012] [US1] Implement server/config.py - ServerConfig dataclass
  - Fields: host, port, max_connections, message_size_limit, heartbeat_interval
  - Method: from_env() - Load from environment variables with defaults
  - Validation: port range 1-65535, max_connections > 0

- [ ] [T013] [US1] Implement server/socket_server.py - Main server class (basic structure)
  - Class: SocketServer with __init__(config: ServerConfig)
  - Method: start() - Create socket, bind, listen
  - Method: stop() - Close socket gracefully
  - Method: _setup_socket() - Configure SO_REUSEADDR, set timeout

- [ ] [T014] [P] [US1] Add logging configuration to server/socket_server.py
  - Setup logger with format: [timestamp] [level] [Server] message
  - Log levels: INFO for startup, ERROR for failures

- [ ] [T015] [P] [US1] Add signal handling for graceful shutdown (SIGINT/SIGTERM)
  - Handle Ctrl+C to call stop() method
  - Log shutdown message

- [ ] [T016] [US1] Create server __main__.py entry point
  - Load config, create server instance, call start()
  - Enable running with: `python -m server.socket_server`

### Testing Tasks (US1)

- [ ] [T017] [P] [US1] Create tests/unit/test_server_config.py
  - Test: Valid config creation
  - Test: Environment variable loading
  - Test: Validation (invalid port, negative max_connections)

- [ ] [T018] [P] [US1] Create tests/integration/test_server_startup.py
  - Test: Server starts and listens on correct port
  - Test: Port-in-use error when starting second instance
  - Test: Graceful shutdown closes socket

**Phase Complete When**: Server can start, listen, and shut down cleanly

---

## Phase 4: User Story 2 - Client Connection (P1)

**Story Goal**: Enable client to connect to running server

**Independent Test Criteria**:
- Client connects without errors
- Server logs "Client connected from <address>"
- Client receives connection success confirmation
- Can verify with logs from both server and client

### Implementation Tasks

- [ ] [T019] [US2] Create client/__init__.py

- [ ] [T020] [US2] Implement client/config.py - ClientConfig dataclass
  - Fields: server_host, server_port, connection_timeout, retry_attempts, retry_delay
  - Method: from_env() - Load from environment with defaults
  - Validation: port range, timeout > 0, retry_attempts >= 0

- [ ] [T021] [US2] Implement client/socket_client.py - Main client class (basic structure)
  - Class: SocketClient with __init__(config: ClientConfig)
  - Method: connect() - Establish connection with retry logic
  - Method: disconnect() - Close connection gracefully
  - Method: _attempt_connection() - Single connection attempt

- [ ] [T022] [P] [US2] Add logging to client/socket_client.py
  - Setup logger with format: [timestamp] [level] [Client] message
  - Log connection attempts, success, failures

- [ ] [T023] [US2] Update server/socket_server.py - Accept connections
  - Method: _accept_connections() - Main accept loop
  - Create new thread for each accepted connection
  - Log client address on accept

- [ ] [T024] [US2] Create server/connection_handler.py - Handle individual connections
  - Class: ConnectionHandler(socket, address)
  - Method: run() - Main connection handling loop (placeholder for now)
  - Method: close() - Clean up connection

- [ ] [T025] [US2] Update server to use ConnectionHandler for each client
  - Create ConnectionHandler instance per accept()
  - Start handler in new thread
  - Track active connections in server

- [ ] [T026] [US2] Create client __main__.py entry point
  - Load config, create client, call connect()
  - Enable running with: `python -m client.socket_client`

### Testing Tasks (US2)

- [ ] [T027] [P] [US2] Create tests/unit/test_client_config.py
  - Test: Valid config creation
  - Test: Retry logic parameters
  - Test: Validation

- [ ] [T028] [P] [US2] Create tests/integration/test_connection.py
  - Test: Client connects to running server
  - Test: Connection refused when server not running
  - Test: Connection timeout after configured duration
  - Test: Retry logic works (fail N times, succeed on N+1)

**Phase Complete When**: Client can connect to server, server tracks connection, both log appropriately

---

## Phase 5: User Story 3 - Text Messaging (P1)

**Story Goal**: Exchange text messages between client and server

**Independent Test Criteria**:
- Client sends "Hello" → Server receives and logs it
- Server sends "Echo: Hello" → Client receives and displays it
- Round-trip completes in <100ms locally
- Can manually verify by sending multiple messages

### Implementation Tasks

- [ ] [T029] [US3] Implement server/connection_handler.py - Message receiving
  - Method: _receive_message() - Read length-prefix + payload using common/protocol
  - Handle incomplete reads (loop until full message received)
  - Validate message size against limit

- [ ] [T030] [US3] Implement server/connection_handler.py - Message processing
  - Method: _process_message(data: dict) - Parse Message object
  - For type="text": Create echo response with "Echo: {content}"
  - Handle validation errors, return error message

- [ ] [T031] [US3] Implement server/connection_handler.py - Message sending
  - Method: _send_message(message: Message) - Encode and send using common/protocol
  - Handle socket errors, log failures

- [ ] [T032] [US3] Update server/connection_handler.py run() - Main loop
  - Loop: receive → process → send response
  - Break on disconnect or error
  - Log all messages at DEBUG level

- [ ] [T033] [US3] Implement client/socket_client.py - Message sending
  - Method: send_message(content: str) - Create Message, encode, send
  - Validate content not empty
  - Generate message_id (UUID4)

- [ ] [T034] [US3] Implement client/socket_client.py - Message receiving
  - Method: receive_message() -> Message - Decode response
  - Handle timeouts, connection lost
  - Parse and return Message object

- [ ] [T035] [US3] Update client __main__.py - Interactive message loop
  - Loop: prompt user → send → receive → display
  - Commands: "exit" or "quit" to disconnect
  - Display: "[Server Echo]: {content}"

### Testing Tasks (US3)

- [ ] [T036] [P] [US3] Create tests/integration/test_message_exchange.py
  - Test: Send "Hello" → Receive "Echo: Hello"
  - Test: Multiple messages in sequence
  - Test: Empty message validation error
  - Test: Oversized message rejected

- [ ] [T037] [P] [US3] Create tests/unit/test_message_validation.py
  - Test: Valid Message object creation
  - Test: Invalid message type rejected
  - Test: Missing required fields

**Phase Complete When**: Can interactively send text messages and receive echoes

**🎉 MVP COMPLETE** - You now have a working Socket demo! Remaining phases are enhancements.

---

## Phase 6: User Story 4 - JSON Messages (P2)

**Story Goal**: Support structured JSON data exchange

**Independent Test Criteria**:
- Send `{"action": "echo", "data": "test"}` → Receive valid JSON response
- Invalid JSON → Receive error response
- Nested JSON objects preserved correctly

### Implementation Tasks

- [ ] [T038] [US4] Update server/connection_handler.py - JSON processing
  - In _process_message(): Add type="json" handler
  - Parse content as dict, validate structure
  - Return {"status": "success", "echo": <data>}
  - Handle JSON parsing errors

- [ ] [T039] [US4] Update client to support JSON mode
  - Add --json flag to __main__.py
  - Method: send_json_message(data: dict)
  - Display JSON responses formatted

- [ ] [T040] [P] [US4] Create docs/examples/json_exchange.py
  - Example script showing JSON message exchange
  - Demonstrate nested objects, arrays, various types

### Testing Tasks (US4)

- [ ] [T041] [P] [US4] Add JSON tests to tests/integration/test_message_exchange.py
  - Test: Valid JSON echo
  - Test: Invalid JSON format returns error
  - Test: Complex nested structures

**Phase Complete When**: Can send/receive JSON messages with proper validation

---

## Phase 7: User Story 5 - Concurrent Clients (P2)

**Story Goal**: Multiple clients connect and communicate independently

**Independent Test Criteria**:
- Start 3 clients simultaneously → All connect
- Each client sends unique message → Each receives own echo only
- One client disconnects → Others unaffected

### Implementation Tasks

- [ ] [T042] [US5] Add thread safety to server - Connection tracking
  - Use threading.Lock for connection list modifications
  - Ensure thread-safe logging

- [ ] [T043] [P] [US5] Create docs/examples/multiple_clients.py
  - Script: Start server, create N client threads
  - Each client sends numbered messages
  - Verify no message mixing

### Testing Tasks (US5)

- [ ] [T044] [P] [US5] Create tests/integration/test_concurrent_clients.py
  - Test: 5 clients connect simultaneously
  - Test: Concurrent message sending (no interference)
  - Test: One disconnect doesn't affect others

**Phase Complete When**: 10+ clients can communicate concurrently without issues

---

## Phase 8: User Story 6 - Reconnection (P3)

**Story Goal**: Client handles disconnections and reconnects

**Independent Test Criteria**:
- Kill server while client connected → Client detects and logs "Connection lost"
- Restart server → Client auto-reconnects within 10 seconds
- Manual reconnect command works

### Implementation Tasks

- [ ] [T045] [US6] Implement heartbeat mechanism in server
  - Thread: Periodically send PING to all clients
  - Track missed PONGs, disconnect after 3 misses
  - Use messages with type="ping"

- [ ] [T046] [US6] Implement heartbeat response in client
  - Background thread: Listen for PING, respond with PONG
  - Use threading.Thread daemon=True

- [ ] [T047] [US6] Add reconnection logic to client
  - Detect connection lost (socket error, timeout)
  - Auto-retry with exponential backoff
  - Configurable: max retries, base delay

- [ ] [T048] [US6] Add manual reconnect command in client
  - Command: "/reconnect" triggers immediate reconnect attempt

### Testing Tasks (US6)

- [ ] [T049] [P] [US6] Create tests/integration/test_reconnection.py
  - Test: Server shutdown detected
  - Test: Automatic reconnection succeeds
  - Test: Heartbeat timeout triggers disconnect

**Phase Complete When**: Client survives server restarts with auto-reconnection

---

## Phase 9: Polish & Documentation

**Goal**: Complete documentation, examples, and polish

- [ ] [T050] [P] Create docs/protocol.md - Protocol specification
  - Document message format, frame structure, message types
  - Include wire format diagram, examples

- [ ] [T051] [P] Create docs/architecture.md - Architecture overview
  - System diagram (client ↔ server)
  - Threading model, data flow
  - Key design decisions

- [ ] [T052] [P] Create docs/examples/basic_echo.py
  - Standalone script: start server, send message, stop
  - Useful for quick verification

- [ ] [T053] [P] Create docs/examples/error_handling.py
  - Demonstrate all error scenarios
  - Show proper exception handling

- [ ] [T054] [P] Add comprehensive docstrings to all modules
  - Use Google-style docstrings
  - Include: Args, Returns, Raises, Examples

- [ ] [T055] [P] Add type hints to all functions
  - Use: str, int, dict, Message, etc.
  - Enable mypy checking (optional)

- [ ] [T056] Run full test suite with coverage report
  - `pytest --cov=. --cov-report=html`
  - Verify >80% coverage target met

---

## Execution Summary

### MVP Tasks (P1 Stories - US1, US2, US3)
**Task Range**: T001-T037
**Estimated Time**: 4-6 hours
**Deliverable**: Working echo server with single client

### Enhancement Tasks (P2 Stories - US4, US5)
**Task Range**: T038-T044
**Estimated Time**: 2-3 hours
**Deliverable**: JSON support + concurrent clients

### Advanced Tasks (P3 Story - US6)
**Task Range**: T045-T049
**Estimated Time**: 2-3 hours
**Deliverable**: Robust reconnection handling

### Polish Tasks
**Task Range**: T050-T056
**Estimated Time**: 2-3 hours
**Deliverable**: Complete documentation

---

## Parallelization Guide

### Within Phase 1 (Setup)
Tasks T001-T005 are fully parallel - all create different files.

### Within Phase 2 (Foundation)
Tasks T006-T009 have dependencies, but T010 (tests) can run parallel.

### Within User Story Phases
Tasks marked [P] can run in parallel:
- Test tasks are always parallel with implementation
- Different file modifications are parallel
- Same-file edits must be sequential

### Example Parallel Execution (Phase 3)
```
Thread 1: T011 → T012 → T013
Thread 2: T014 (parallel with T013)
Thread 1: T015 → T016
Thread 2: T017 → T018 (tests, parallel with T015-T016)
```

---

## Success Criteria Mapping

From [spec.md](./spec.md) Success Criteria:

- **SC-001** (5-min setup): Met after T001-T005 + quickstart
- **SC-002** (10 concurrent clients): Tested in T044
- **SC-003** (50ms RTT): Measured in T036
- **SC-004** (1hr/10k messages): Stress test in T056
- **SC-005** (80% coverage): Verified in T056
- **SC-006** (10-min onboarding): Met by quickstart.md + README
- **SC-007** (client isolation): Tested in T044

---

## Ready to Implement!

**Next Step**: Run `/speckit.implement` to begin task execution, or start manually with Phase 1 tasks.

**Recommendation**: Commit after completing each phase to maintain clean history.

**Pro Tips**:
- Focus on MVP first (T001-T037)
- Test each phase before moving to next
- Use `git stash` if you need to switch contexts mid-phase
- Reference [data-model.md](./data-model.md) and [contracts/socket-protocol.md](./contracts/socket-protocol.md) while coding
