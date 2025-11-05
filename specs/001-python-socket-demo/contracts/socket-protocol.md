# Socket Protocol Contract

**Version**: 1.0.0
**Feature**: Python Socket 前后端分离架构 Demo
**Date**: 2025-10-30

## Overview

This document defines the contract for socket-based communication between the client and server. Unlike REST APIs, socket communication is bidirectional and stateful.

## Connection Contract

### Client → Server: Establish Connection

**Operation**: TCP socket connection

**Request**:
- **Transport**: TCP
- **Host**: Configurable (default: localhost)
- **Port**: Configurable (default: 8888)
- **Timeout**: 10 seconds

**Success Response**:
- Connection established (socket connected)
- Server ready to receive messages

**Error Responses**:
- `ConnectionRefusedError`: Server not running or port blocked
- `socket.timeout`: Connection attempt exceeded timeout
- `OSError`: Network unreachable or other OS-level errors

**Client Behavior**:
- Retry up to 3 times with 2-second delay on failure
- Log all connection attempts
- Raise `ServerUnavailableError` after exhausting retries

---

## Message Exchange Contract

### Protocol Frame Format

All messages follow this wire format:

```
+------------------+------------------------+
| Length (4 bytes) | Payload (N bytes)      |
| Big-endian uint  | UTF-8 JSON string      |
+------------------+------------------------+
```

**Length Field**:
- Type: 32-bit unsigned integer
- Encoding: Big-endian (network byte order)
- Value: Number of bytes in payload
- Range: 0 to 1,048,576 (1MB)

**Payload Field**:
- Type: String
- Encoding: UTF-8
- Format: JSON object
- Max Size: 1MB

---

### Message Types

All messages must include these fields:
```json
{
  "type": "text|json|ping|pong|error",
  "content": "<varies by type>",
  "timestamp": 1698765432.123,
  "message_id": "uuid-v4"
}
```

---

### Client → Server: Text Message

**Purpose**: Send plain text message to server

**Request**:
```json
{
  "type": "text",
  "content": "Hello, server!",
  "timestamp": 1698765432.123,
  "message_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Success Response**:
```json
{
  "type": "text",
  "content": "Echo: Hello, server!",
  "timestamp": 1698765432.456,
  "message_id": "550e8400-e29b-41d4-a716-446655440001"
}
```

**Error Responses**:
```json
{
  "type": "error",
  "content": {
    "code": "INVALID_FORMAT",
    "message": "Content cannot be empty",
    "details": {}
  },
  "timestamp": 1698765432.789,
  "message_id": "550e8400-e29b-41d4-a716-446655440002"
}
```

---

### Client → Server: JSON Message

**Purpose**: Send structured data to server

**Request**:
```json
{
  "type": "json",
  "content": {
    "action": "echo",
    "data": {"key": "value", "number": 42}
  },
  "timestamp": 1698765432.123,
  "message_id": "550e8400-e29b-41d4-a716-446655440003"
}
```

**Success Response**:
```json
{
  "type": "json",
  "content": {
    "status": "success",
    "echo": {"key": "value", "number": 42}
  },
  "timestamp": 1698765432.456,
  "message_id": "550e8400-e29b-41d4-a716-446655440004"
}
```

**Error Responses**:
```json
{
  "type": "error",
  "content": {
    "code": "INVALID_JSON",
    "message": "Content must be a valid JSON object",
    "details": {"received_type": "string"}
  },
  "timestamp": 1698765432.789,
  "message_id": "550e8400-e29b-41d4-a716-446655440005"
}
```

---

### Server → Client: Ping (Heartbeat)

**Purpose**: Check if client is still alive

**Request**:
```json
{
  "type": "ping",
  "content": "",
  "timestamp": 1698765432.123,
  "message_id": "550e8400-e29b-41d4-a716-446655440006"
}
```

**Expected Response from Client**:
```json
{
  "type": "pong",
  "content": "",
  "timestamp": 1698765432.456,
  "message_id": "550e8400-e29b-41d4-a716-446655440007"
}
```

**Timeout**: 5 seconds
**Behavior**: After 3 consecutive missed pongs, server closes connection

---

## Error Handling Contract

### Error Message Format

All errors follow this structure:

```json
{
  "type": "error",
  "content": {
    "code": "ERROR_CODE",
    "message": "Human-readable description",
    "details": {}  // Optional additional context
  },
  "timestamp": 1698765432.789,
  "message_id": "uuid-v4"
}
```

### Error Codes

| Code | HTTP Equivalent | Description | Recoverable |
|------|----------------|-------------|-------------|
| `MESSAGE_TOO_LARGE` | 413 | Message exceeds 1MB limit | Yes - send smaller message |
| `INVALID_FORMAT` | 400 | Message structure invalid | Yes - fix message format |
| `INVALID_JSON` | 400 | JSON parsing failed | Yes - send valid JSON |
| `PROTOCOL_ERROR` | 400 | Protocol frame malformed | No - connection will close |
| `SERVER_BUSY` | 503 | Max connections reached | Yes - retry later |
| `TIMEOUT` | 408 | Operation timed out | Yes - retry |
| `INTERNAL_ERROR` | 500 | Unexpected server error | Maybe - retry once |

---

## Connection Lifecycle Contract

### 1. Connection Establishment

```
Client                          Server
  |                               |
  |-------- TCP Connect --------->|
  |                               |
  |<------- ACK (connected) ------|
  |                               |
  | Connection Active             |
```

### 2. Normal Message Exchange

```
Client                          Server
  |                               |
  |-------- Text Message -------->|
  |                               | (process)
  |<------- Echo Response --------|
  |                               |
  |-------- JSON Message -------->|
  |                               | (process)
  |<------- JSON Response --------|
```

### 3. Heartbeat Cycle

```
Client                          Server
  |                               |
  |                               |--- (30s timer)
  |<---------- PING --------------|
  |                               |
  |----------- PONG ------------->|
  |                               |--- (reset timer)
```

### 4. Graceful Disconnection

```
Client                          Server
  |                               |
  |-------- close() ------------->|
  |                               | (cleanup)
  |<------- FIN ------------------|
  |                               |
  | Connection Closed             |
```

### 5. Error-Induced Disconnection

```
Client                          Server
  |                               |
  |--- (invalid message) -------->|
  |                               | (validate)
  |<----- Error Message ----------|
  |<----- close() ----------------|
  |                               |
  | Connection Closed             |
```

---

## Behavioral Contracts

### Server Guarantees

1. **Message Ordering**: Messages from a single client are processed in order
2. **Isolation**: Messages from different clients do not interfere
3. **Responsiveness**: Respond to valid messages within 100ms under normal load
4. **Resource Cleanup**: Always close sockets and free resources on disconnect
5. **Error Reporting**: Always send error message before closing on protocol violations

### Client Guarantees

1. **Heartbeat Response**: Always respond to PING with PONG within 5 seconds
2. **Clean Shutdown**: Call close() before exiting to allow graceful cleanup
3. **Retry Logic**: Implement exponential backoff for connection retries
4. **Message Validation**: Validate message format before sending
5. **Error Handling**: Handle all error codes appropriately

---

## Message Size Limits

| Component | Limit | Rationale |
|-----------|-------|-----------|
| Maximum Message Size | 1 MB | Prevents memory exhaustion |
| Minimum Message Size | 0 bytes | Allow empty heartbeats |
| Frame Header Size | 4 bytes | Fixed protocol overhead |
| Maximum Connections | 10 | Demo limitation |

---

## Timeout Values

| Operation | Timeout | Behavior on Timeout |
|-----------|---------|---------------------|
| Connection Establishment | 10s | Raise ConnectionError |
| Message Send | 5s | Raise TimeoutError |
| Message Receive | None | Block indefinitely (or until disconnect) |
| Heartbeat Response | 5s | Mark as missed, close after 3 |

---

## Threading & Concurrency Contract

### Server Threading Model

- **Main Thread**: Accept new connections
- **Per-Connection Thread**: Handle individual client communication
- **Heartbeat Thread**: Monitor all connections for liveness

**Thread Safety**:
- Connection list protected by `threading.Lock`
- Each connection has independent socket (no sharing)
- Logging is thread-safe (Python logging module handles this)

### Client Threading Model

- **Main Thread**: User interaction, send messages
- **Receive Thread**: Listen for incoming messages
- **Heartbeat Thread**: Respond to pings

**Thread Safety**:
- Socket send/recv operations are thread-safe at OS level
- Message queue (if used) protected by `queue.Queue`

---

## Versioning

**Current Version**: 1.0.0

**Compatibility Promise**:
- Minor version changes (1.x.0) are backward compatible
- Major version changes (2.0.0) may break compatibility
- Clients and servers with mismatched major versions should not interoperate

**Version Negotiation** (Future Enhancement):
- Not implemented in v1.0.0
- Could add version field to initial handshake in future versions

---

## Testing Contract

### Contract Tests Required

1. **Connection Tests**:
   - Client can connect to running server
   - Server rejects connections when at capacity
   - Connection timeout works correctly

2. **Message Exchange Tests**:
   - Text messages are echoed correctly
   - JSON messages are parsed and echoed
   - Invalid messages trigger appropriate errors

3. **Heartbeat Tests**:
   - Server sends ping every 30 seconds
   - Client responds with pong
   - Connection closes after 3 missed pongs

4. **Error Handling Tests**:
   - Oversized messages rejected with MESSAGE_TOO_LARGE
   - Invalid JSON rejected with INVALID_JSON
   - Protocol errors close connection

5. **Concurrency Tests**:
   - Multiple clients can connect simultaneously
   - Messages from different clients don't interfere
   - One client disconnect doesn't affect others

---

## Examples

See `docs/examples/` for working code examples demonstrating:
- `basic_echo.py`: Simple text message exchange
- `json_exchange.py`: Structured data exchange
- `multiple_clients.py`: Concurrent client simulation
- `error_handling.py`: Error scenario demonstrations
