# A2A Calculator Agent

一个基于 Agent-to-Agent (A2A) 协议的简单计算器 Agent 示例。

## 功能

- 支持基本数学运算：加法、减法、乘法、除法
- 遵循 A2A 协议规范
- 提供 JSON-RPC 接口

## 前置要求

- Python 3.13+
- [UV](https://docs.astral.sh/uv/)

## 安装与运行

1. 安装依赖：
   ```bash
   uv sync
   ```

2. 启动 Agent 服务：
   ```bash
   uv run python my_agent/main.py
   ```

   服务默认监听 `http://127.0.0.1:9999`

## 测试

使用测试客户端验证：

```bash
uv run python my_agent/test_client.py
```

或使用 curl 命令：

```bash
curl -X POST http://127.0.0.1:9999/ \
  -H "Content-Type: application/json" \
  -H "A2A-Version: 1.0" \
  -d '{
    "jsonrpc": "2.0",
    "method": "SendMessage",
    "params": {
      "message": {
        "message_id": "1",
        "role": "ROLE_USER",
        "parts": [{"text": "2 + 3"}]
      }
    },
    "id": "1"
  }'
```

## 项目结构

```
my-project/
├── my_agent/
│   ├── __init__.py
│   ├── main.py            # 服务入口，配置并启动 Agent
│   ├── agent_executor.py  # 计算逻辑实现
│   └── test_client.py     # 测试客户端
├── pyproject.toml
└── README.md
```

## 协议说明

本示例实现了 A2A 协议 v1.0 的 `SendMessage` 方法。

请求格式：
- 方法名：`SendMessage`
- 角色：`ROLE_USER`
- 需要 `A2A-Version: 1.0` 请求头
