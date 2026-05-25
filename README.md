# MaiBot Telegram Adapter

将 Telegram Bot 接入 [MaiBot](https://github.com/Mai-with-u/MaiBot) 的协议适配器。

## 用途

让 MaiBot（麦麦）能够接收和回复 Telegram 消息，支持群聊和私聊。

## 架构

```
Telegram  <--->  Adapter  <--WebSocket-->  MaiBot API Server
```

## 环境要求

- Python 3.10+
- MaiBot v0.12.2+
- Telegram Bot Token（通过 [@BotFather](https://t.me/BotFather) 创建）

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 编辑配置（首次运行自动生成 config.toml）
vim config.toml

# 3. 启动
python main.py
```

## 配置文件说明 (config.toml)

| 节点 | 字段 | 说明 |
|------|------|------|
| `telegram` | `bot_token` | Bot Token（必填） |
| `maim_message` | `host` | MaiBot API Server 地址 |
| `maim_message` | `port` | 端口（默认 18001） |
| `maim_message` | `api_key` | 连接密钥 |
| `maim_message` | `use_wss` | 启用 WSS |
| `filter` | `group_whitelist` | 群白名单 |
| `filter` | `group_blacklist` | 群黑名单 |
| `filter` | `user_blacklist` | 全局用户黑名单 |
| `logging` | `level` | 日志级别 |

## 项目结构

```
├── main.py              # 入口
├── src/
│   ├── adapter.py       # 核心适配器
│   ├── mmc_com_layer.py # MaiBot 通信层
│   ├── recv_handler.py  # TG → MaiBot 消息转换
│   ├── send_handler.py  # MaiBot → TG 响应发送
│   ├── response_pool.py # 响应缓冲池
│   ├── utils.py         # 访问控制 + 遥测
│   ├── logger.py        # 日志轮转
│   └── config/          # 配置模块
│       ├── config.py
│       ├── config_base.py
│       └── official_configs.py
├── template/
│   └── template_config.toml
└── logs/                # 日志（自动创建）
```

## 开源协议

MIT License — 详见 [LICENSE](LICENSE)
