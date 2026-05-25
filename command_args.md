# command_args.md — MaiBot TG Adapter 启动参数

## 基本用法

```bash
python main.py                          # 使用默认配置文件 config.toml
python main.py -c /path/to/config.toml  # 指定配置文件
python main.py --debug                  # 开启 DEBUG 日志
python main.py --version                # 显示版本信息
```

## 参数列表

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `--config` | `-c` | 配置文件路径 | `config.toml` |
| `--debug` | `-d` | 开启 DEBUG 日志 | `False` |
| `--version` | `-v` | 显示版本号 | — |
| `--help` | `-h` | 显示帮助信息 | — |

## 环境变量

以下环境变量会覆盖配置文件中的对应项：

| 变量 | 对应配置 |
|------|----------|
| `TG_BOT_TOKEN` | `telegram.bot_token` |
| `MAIM_HOST` | `maim_message.host` |
| `MAIM_PORT` | `maim_message.port` |
| `MAIM_API_KEY` | `maim_message.api_key` |
