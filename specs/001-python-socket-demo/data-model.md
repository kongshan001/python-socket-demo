# Data Model

**Feature**: Python Socket 前后端分离架构 Demo
**Date**: 2025-10-30

## Overview

This document defines the core entities and data structures used in the Socket communication system. Since this is a demonstration project focused on communication patterns, the data model is intentionally simple and focused on message exchange rather than business domain entities.

## Core Entities

### 1. Message

**Purpose**: Represents a single unit of communication between client and server.

**Attributes**:
- `type`: str - Message type ("text", "json", "ping", "pong", "error")
- `content`: str | dict - The actual message payload
- `timestamp`: float - Unix timestamp when message was created
- `message_id`: str - Unique identifier for traceability (UUID4)

**Validation Rules**:
- `type` must be one of the allowed values
- `content` cannot be None
- For type="json", content must be a valid dict
- For type="text", content must be a string
- `timestamp` must be a valid Unix timestamp
- `message_id` must be a valid UUID string

**State**: Immutable once created (frozen dataclass)

**Python Representation**:
```python
@dataclass(frozen=True)
class Message:
    type: Literal["text", "json", "ping", "pong", "error"]
    content: Union[str, Dict[str, Any]]
    timestamp: float
    message_id: str  # UUID
```

---

### 2. Connection

**Purpose**: Represents an active client-server connection session.

**Attributes**:
- `connection_id`: str - Unique identifier for this connection (UUID4)
- `client_address`: tuple[str, int] - (IP address, port) of client
- `socket`: socket.socket - The underlying socket object
- `connected_at`: float - Unix timestamp when connection established
- `last_activity`: float - Unix timestamp of last message or heartbeat
- `is_active`: bool - Whether connection is currently active
- `missed_heartbeats`: int - Count of consecutive missed heartbeat responses

**Validation Rules**:
- `client_address` must be a valid (IP, port) tuple
- `socket` must be an active socket object
- `connected_at` <= `last_activity` <= current time
- `missed_heartbeats` >= 0

**State Transitions**:
```
[Created] -> [Active] -> [Closing] -> [Closed]
                ↓
          [Heartbeat Failed]
```

**Lifecycle**:
1. **Created**: Connection object instantiated after accept()
2. **Active**: Actively sending/receiving messages
3. **Heartbeat Failed**: Missed >3 heartbeats, pending cleanup
4. **Closing**: Graceful shutdown initiated
5. **Closed**: Socket closed, resources released

---

### 3. ServerConfig

**Purpose**: Configuration parameters for the server.

**Attributes**:
- `host`: str - IP address to bind to (default: "0.0.0.0")
- `port`: int - Port number to listen on (default: 8888)
- `max_connections`: int - Maximum concurrent connections (default: 10)
- `message_size_limit`: int - Maximum message size in bytes (default: 1048576 = 1MB)
- `heartbeat_interval`: float - Seconds between heartbeat checks (default: 30.0)
- `heartbeat_timeout`: int - Missed heartbeats before disconnect (default: 3)
- `buffer_size`: int - Socket recv buffer size (default: 4096)

**Validation Rules**:
- `port` must be 1-65535
- `max_connections` must be > 0
- `message_size_limit` must be > 0 and <= 10MB
- `heartbeat_interval` must be > 0
- `heartbeat_timeout` must be > 0
- `buffer_size` must be > 0

**Source**: Environment variables or defaults

---

### 4. ClientConfig

**Purpose**: Configuration parameters for the client.

**Attributes**:
- `server_host`: str - Server IP address (default: "localhost")
- `server_port`: int - Server port number (default: 8888)
- `connection_timeout`: float - Seconds to wait for connection (default: 10.0)
- `retry_attempts`: int - Number of connection retry attempts (default: 3)
- `retry_delay`: float - Seconds between retry attempts (default: 2.0)
- `buffer_size`: int - Socket recv buffer size (default: 4096)

**Validation Rules**:
- `server_port` must be 1-65535
- `connection_timeout` must be > 0
- `retry_attempts` must be >= 0
- `retry_delay` must be >= 0
- `buffer_size` must be > 0

**Source**: Environment variables or defaults

---

### 5. Protocol Frame

**Purpose**: Wire format for transmitting messages over the socket.

**Structure**:
```
+------------------+------------------------+
| Length (4 bytes) | Payload (N bytes)      |
| Big-endian int   | UTF-8 encoded string   |
+------------------+------------------------+
```

**Attributes** (logical, not a class):
- `length`: int - Number of bytes in payload (0 to message_size_limit)
- `payload`: bytes - UTF-8 encoded message data

**Validation Rules**:
- `length` must match actual payload size
- `length` must be <= message_size_limit
- `payload` must be valid UTF-8

**Encoding/Decoding**:
- Encode: `struct.pack('>I', len(payload)) + payload`
- Decode: Read 4 bytes, unpack length, read length bytes

---

## Relationships

```
Server (1) ----manages----> (N) Connection
Connection (1) ----exchanges----> (M) Message
Client (1) ----sends/receives----> (M) Message
Protocol ----formats----> Message
```

**Cardinality**:
- One Server manages multiple (0-max_connections) Connections
- Each Connection exchanges multiple Messages over its lifetime
- One Client sends/receives multiple Messages
- All Messages are formatted using the Protocol specification

---

## Message Types & Schemas

### Text Message
```json
{
  "type": "text",
  "content": "Hello, server!",
  "timestamp": 1698765432.123,
  "message_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### JSON Message
```json
{
  "type": "json",
  "content": {
    "action": "echo",
    "data": {"key": "value"}
  },
  "timestamp": 1698765432.123,
  "message_id": "550e8400-e29b-41d4-a716-446655440001"
}
```

### Ping Message (Heartbeat)
```json
{
  "type": "ping",
  "content": "",
  "timestamp": 1698765432.123,
  "message_id": "550e8400-e29b-41d4-a716-446655440002"
}
```

### Pong Message (Heartbeat Response)
```json
{
  "type": "pong",
  "content": "",
  "timestamp": 1698765432.456,
  "message_id": "550e8400-e29b-41d4-a716-446655440003"
}
```

### Error Message
```json
{
  "type": "error",
  "content": {
    "code": "INVALID_FORMAT",
    "message": "Message exceeds size limit",
    "details": {"limit": 1048576, "actual": 2097152}
  },
  "timestamp": 1698765432.789,
  "message_id": "550e8400-e29b-41d4-a716-446655440004"
}
```

---

## Error Codes

Standard error codes returned in error messages:

| Code | Description |
|------|-------------|
| `INVALID_FORMAT` | Message format validation failed |
| `MESSAGE_TOO_LARGE` | Message exceeds size limit |
| `INVALID_JSON` | JSON parsing failed |
| `PROTOCOL_ERROR` | Protocol frame malformed |
| `TIMEOUT` | Operation exceeded time limit |
| `SERVER_BUSY` | Max connections reached |
| `INTERNAL_ERROR` | Unexpected server error |

---

## Persistence

**Note**: This demonstration project does NOT persist any data.

- Messages are transient - exist only in memory during transmission
- Connections are ephemeral - no session storage
- Logs are written to console (can be redirected to files)

For production systems, consider:
- Message queues (Redis, RabbitMQ) for durability
- Connection state in distributed cache
- Persistent logs (ELK stack, CloudWatch)
- Message history in database

---

## Validation Summary

All entities have validation implemented through:
1. Python type hints (mypy static checking)
2. Dataclass field validators
3. Runtime validation in constructors
4. Protocol-level validation during encoding/decoding

Invalid data results in specific exceptions from `common/exceptions.py`.
