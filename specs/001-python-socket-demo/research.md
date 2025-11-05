# Research & Technology Decisions

**Feature**: Python Socket 前后端分离架构 Demo
**Date**: 2025-10-30
**Status**: Complete

## Overview

This document captures key technology decisions and research findings for implementing a Python-based Socket communication system with front-end/back-end separation.

## Technology Stack Decisions

### 1. Concurrency Model: Threading vs Asyncio

**Decision**: Use **threading** for the initial implementation, with asyncio as a documented alternative.

**Rationale**:
- Threading provides simpler, more intuitive code for socket handling
- Easier for educational/demo purposes to understand
- Python's `socket` module integrates naturally with threads
- Global Interpreter Lock (GIL) impact is minimal for I/O-bound socket operations
- Asyncio can be added as an alternative implementation to demonstrate both approaches

**Alternatives Considered**:
- **Asyncio**: More efficient for high-concurrency scenarios, but adds complexity
- **Multiprocessing**: Overkill for this demo, adds IPC overhead
- **Select/Poll**: Lower-level, less Pythonic for demo purposes

**Implementation**: Use `threading.Thread` per client connection with proper thread safety for shared resources.

---

### 2. Message Protocol Design

**Decision**: Length-prefixed message protocol with UTF-8 encoding.

**Rationale**:
- Solves the message boundary problem inherent in TCP streams
- Format: `<4-byte length><message payload>`
- 4 bytes allows messages up to 4GB (we'll limit to 1MB)
- Simple to implement and understand
- Works for both text and JSON messages

**Alternatives Considered**:
- **Delimiter-based (\\n)**: Fails with messages containing newlines
- **Fixed-length**: Inflexible, wastes bandwidth
- **HTTP-style headers**: Overkill for this scope

**Protocol Structure**:
```
[4 bytes: message length in big-endian][N bytes: UTF-8 encoded message]
```

---

### 3. Connection Management

**Decision**: Heartbeat mechanism with 30-second intervals.

**Rationale**:
- Detects dead connections (crashed clients, network failures)
- 30 seconds balances responsiveness vs network overhead
- Server sends PING, client responds with PONG
- 3 missed heartbeats = connection considered dead

**Alternatives Considered**:
- **TCP Keep-Alive**: OS-dependent, long timeouts (hours)
- **No heartbeat**: Can't detect silent failures
- **Shorter intervals (<10s)**: Unnecessary network chatter for demo

---

### 4. Error Handling Strategy

**Decision**: Custom exception hierarchy + structured error responses.

**Rationale**:
- `common/exceptions.py` defines all custom exceptions
- Server returns JSON error responses: `{"status": "error", "message": "...", "code": "..."}`
- Client distinguishes network errors, protocol errors, and application errors
- All errors logged with appropriate severity levels

**Exception Hierarchy**:
```
SocketDemoException (base)
├── ConnectionError
│   ├── ServerUnavailableError
│   └── ConnectionLostError
├── ProtocolError
│   ├── InvalidMessageFormat
│   └── MessageTooLargeError
└── TimeoutError
```

---

### 5. Configuration Management

**Decision**: Simple config classes with environment variable overrides.

**Rationale**:
- `server/config.py` and `client/config.py` with dataclass-based config
- Default values in code, overridable via environment variables
- No external config files needed for demo simplicity

**Configuration Parameters**:

Server:
- `HOST`: Default "0.0.0.0"
- `PORT`: Default 8888
- `MAX_CONNECTIONS`: Default 10
- `MESSAGE_SIZE_LIMIT`: Default 1MB
- `HEARTBEAT_INTERVAL`: Default 30s

Client:
- `SERVER_HOST`: Default "localhost"
- `SERVER_PORT`: Default 8888
- `CONN_TIMEOUT`: Default 10s
- `RETRY_ATTEMPTS`: Default 3
- `RETRY_DELAY`: Default 2s

---

### 6. Logging Strategy

**Decision**: Python `logging` module with structured format.

**Rationale**:
- Standard library, well-understood
- Separate loggers for server and client
- Format: `[timestamp] [level] [component] message`
- Console output for demo, easily extensible to files

**Log Levels**:
- DEBUG: Protocol-level details (message send/receive)
- INFO: Connection events (connect, disconnect)
- WARNING: Recoverable errors (heartbeat miss, retry)
- ERROR: Unrecoverable errors (protocol violations)

---

### 7. Testing Strategy

**Decision**: Pytest with fixtures for client/server lifecycle.

**Rationale**:
- Industry standard for Python testing
- Fixture-based setup/teardown simplifies test isolation
- `pytest-cov` for coverage reporting
- Separate unit and integration test directories

**Test Categories**:
1. **Unit Tests**: Protocol encoding/decoding, message validation, config
2. **Integration Tests**: Full client-server communication cycles
3. **Connection Tests**: Connect, disconnect, reconnect, timeout scenarios
4. **Concurrency Tests**: Multiple clients, interleaved messages

---

## Implementation Best Practices

### Socket Programming
- Always set socket timeout to avoid indefinite blocks
- Use `socket.SO_REUSEADDR` to avoid "address already in use" errors
- Properly close sockets in finally blocks or context managers
- Handle `SIGINT` (Ctrl+C) for graceful shutdown

### Threading
- Use `threading.Event` for clean shutdown signaling
- Join all threads before process exit
- Use thread-safe queues for inter-thread communication if needed
- Avoid shared mutable state; prefer message passing

### Error Handling
- Catch specific exceptions, not bare `except:`
- Log before re-raising exceptions
- Provide context in error messages (what operation failed, why)
- Don't expose internal details in client-facing errors

### Code Organization
- Keep socket I/O in dedicated methods
- Separate protocol logic from business logic
- Use type hints for all public APIs
- Document threading model in docstrings

---

## Performance Considerations

### Expected Performance
- **Latency**: <10ms locally, <50ms over LAN
- **Throughput**: Limited by GIL, expect ~1000 msg/sec per connection
- **Concurrency**: 10 simultaneous connections (demo limit)
- **Memory**: <10MB per connection under normal load

### Known Limitations
- Threading is not optimal for >100 concurrent connections
- GIL limits CPU-bound message processing
- No message compression (not needed for demo)
- No connection pooling on client side

### Future Optimizations (Out of Scope)
- Asyncio implementation for comparison
- Message batching to reduce syscalls
- Binary protocol for efficiency
- Connection multiplexing

---

## Security Considerations (Demo Context)

**Note**: This is a demonstration project. Production deployments would require:

- TLS/SSL encryption for message confidentiality
- Authentication mechanism (tokens, certificates)
- Authorization for different message types
- Rate limiting to prevent DoS
- Input sanitization to prevent injection attacks
- Audit logging for security events

For this demo:
- ✅ Input validation (message size, format)
- ✅ Resource limits (connection count, message size)
- ✅ Proper error handling without info leakage
- ❌ No encryption (plaintext over network)
- ❌ No authentication (any client can connect)
- ❌ No authorization (all clients have same permissions)

---

## Open Questions (Resolved)

All initial unknowns from the technical context have been resolved:
- ✅ Concurrency model: Threading
- ✅ Protocol format: Length-prefixed
- ✅ Connection management: Heartbeat-based
- ✅ Testing framework: Pytest
- ✅ Configuration approach: Dataclasses + env vars

No further research required. Ready to proceed to Phase 1 (Design & Contracts).
