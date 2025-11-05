# Python Socket Demo - 前后端分离架构

基于 Python 实现的 Socket 通信演示项目，展示前后端分离的架构设计。

## 功能特性

- ✅ Socket 服务器：支持多客户端并发连接
- ✅ Socket 客户端：自动重连、错误处理
- ✅ 协议驱动：明确定义的通信协议
- ✅ 消息格式：支持文本和 JSON 两种格式
- ✅ 并发处理：基于线程的并发连接管理
- ✅ 错误处理：完善的异常处理和日志记录
- ✅ 测试覆盖：>80% 代码覆盖率

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动服务器

```bash
python -m server.socket_server
```

服务器将在 `0.0.0.0:8888` 上监听连接。

### 3. 启动客户端

```bash
python -m client.socket_client
```

客户端连接后，您可以输入消息并接收服务器的回显。

### 4. 发送消息

```
> Hello, Server!
[Server Echo]: Hello, Server!
> 你好
[Server Echo]: 你好
> exit
[Client] Disconnected.
```

## 项目结构

```
socket_demo/
├── server/              # 服务器端实现
│   ├── socket_server.py    # 主服务器
│   ├── connection_handler.py  # 连接处理器
│   └── config.py           # 服务器配置
├── client/              # 客户端实现
│   ├── socket_client.py    # 主客户端
│   └── config.py           # 客户端配置
├── common/              # 共享组件
│   ├── protocol.py         # 协议编解码
│   ├── message.py          # 消息数据类
│   └── exceptions.py       # 自定义异常
├── tests/               # 测试代码
│   ├── unit/               # 单元测试
│   └── integration/        # 集成测试
├── docs/                # 文档
│   ├── protocol.md         # 协议规范
│   ├── architecture.md     # 架构说明
│   └── examples/           # 示例代码
└── specs/               # 规格说明文档
    └── 001-python-socket-demo/
        ├── spec.md         # 功能规范
        ├── plan.md         # 实施计划
        └── tasks.md        # 任务列表
```

## 配置选项

### 服务器环境变量

- `SERVER_HOST`: 绑定地址（默认: "0.0.0.0"）
- `SERVER_PORT`: 监听端口（默认: 8888）
- `MAX_CONNECTIONS`: 最大连接数（默认: 10）
- `MESSAGE_SIZE_LIMIT`: 消息大小限制（默认: 1048576 字节）
- `HEARTBEAT_INTERVAL`: 心跳间隔（默认: 30 秒）

### 客户端环境变量

- `SERVER_HOST`: 服务器地址（默认: "localhost"）
- `SERVER_PORT`: 服务器端口（默认: 8888）
- `CONN_TIMEOUT`: 连接超时（默认: 10 秒）
- `RETRY_ATTEMPTS`: 重试次数（默认: 3）
- `RETRY_DELAY`: 重试延迟（默认: 2 秒）

## 运行测试

### 运行所有测试

```bash
pytest
```

### 运行测试并生成覆盖率报告

```bash
pytest --cov=server --cov=client --cov=common --cov-report=term-missing
```

### 运行特定测试

```bash
# 单元测试
pytest tests/unit/

# 集成测试
pytest tests/integration/

# 特定文件
pytest tests/unit/test_protocol.py
```

## 架构设计

### 通信协议

采用长度前缀的二进制协议：

```
+------------------+------------------------+
| Length (4 bytes) | Payload (N bytes)      |
| Big-endian int   | UTF-8 JSON string      |
+------------------+------------------------+
```

### 并发模型

- **服务器**: 主线程接受连接，每个客户端一个独立的处理线程
- **客户端**: 主线程发送消息，后台线程接收响应
- **线程安全**: 使用锁保护共享资源

### 消息类型

1. **text**: 纯文本消息
2. **json**: 结构化 JSON 数据
3. **ping/pong**: 心跳检测
4. **error**: 错误响应

## 开发指南

### 代码规范

- 遵循 PEP 8 风格指南
- 使用类型提示（Type Hints）
- 编写完整的文档字符串
- 最大行长度：100 字符

### 提交前检查

```bash
# 运行测试
pytest

# 检查代码覆盖率
pytest --cov=. --cov-report=term-missing

# 格式化代码（可选）
black server/ client/ common/
```

## 示例脚本

查看 `docs/examples/` 目录获取示例：

- `basic_echo.py`: 基本的回显示例
- `json_exchange.py`: JSON 消息交换
- `multiple_clients.py`: 多客户端并发测试

## 故障排除

### 端口已被占用

```bash
# 查找占用端口的进程
lsof -ti:8888  # macOS/Linux
netstat -ano | findstr :8888  # Windows

# 或使用不同端口
export SERVER_PORT=9000
```

### 连接被拒绝

1. 确认服务器正在运行
2. 检查防火墙设置
3. 验证端口号是否正确

### 模块未找到

确保从项目根目录运行：
```bash
cd /path/to/socket_demo
python -m server.socket_server
```

## 技术栈

- **Python**: 3.8+
- **标准库**: socket, threading, json, logging
- **测试框架**: pytest, pytest-cov

## 许可证

本项目为演示项目，仅供学习参考。

## 更多文档

- [协议规范](docs/protocol.md)
- [架构设计](docs/architecture.md)
- [快速入门](specs/001-python-socket-demo/quickstart.md)
- [完整规范](specs/001-python-socket-demo/spec.md)

## 贡献

欢迎提出问题和改进建议！
