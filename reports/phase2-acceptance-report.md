# 阶段二：实时数据流构建验收报告

## 验收结论
- 全部验收目标通过：服务启动与API兼容、数据模拟器可控运行、WebSocket路径行为正确、端到端实时消息打通、数据包结构与字段类型准确。

## 环境与服务
- 服务启动：`daphne -p 8000 NetGuard_FTT_api.asgi:application`
- ASGI/Channels 路由：`NetGuard_FTT_api/asgi.py:21-28`
- WebSocket 路由：`traffic_monitor/routing.py:4-5`（`/ws/traffic/`）
- API 健康检查：`traffic_monitor/views.py:9-11`（返回 `{"status":"ok"}`）
- 通道层配置（Redis）：`NetGuard_FTT_api/settings.py:147-154`

## 数据模拟器
- 命令：`python manage.py start_simulation --dataset_dir data/raw --interval 0.5 --limit 0`
- 广播事件：`traffic_monitor/management/commands/start_simulation.py:76-82`, `113-119`, `191-197`（`type: 'traffic_update'`）
- 日志：
  - 启动：`Starting traffic simulation...`
  - 发送：`Sent record X`
  - 缺失数据：`Dataset not found at ...` → `Creating sample data for testing...`
  - 中断：`Simulation stopped by user.`（`Ctrl+C`）
  - 结束：`Simulation finished.`

## WebSocket 服务端
- 合法路径连接：`ws://127.0.0.1:8000/ws/traffic/` 成功
- 非法路径拒绝：`ws://127.0.0.1:8000/ws/invalid_path/` 失败（客户端抛 `InvalidStatus`）
- 多客户端：并发连接成功
- 消费者处理：`traffic_monitor/consumers.py:43-66`
  - 接收事件 `traffic_update`
  - 推理并发送 JSON：`{'raw_data': {...}, 'prediction': {'is_anomaly': 0/1, 'probability': [0,1]}}`

## 端到端数据流
- 前置：服务与模拟器运行
- 流持续性与同步性：客户端持续接收消息，间隔约等于 `--interval`；停止模拟器后消息停止，重启后恢复
- 客户端脚本：`test_websocket.py`
  - 连接与接收：`test_websocket.py:19-38`
  - 结构校验：`test_websocket.py:53-61`

## 关键命令与示例输出
- 启动服务：
  - `daphne -p 8000 NetGuard_FTT_api.asgi:application`
- 健康检查：
  - `curl http://127.0.0.1:8000/api/status/` → `{"status":"ok"}`
- 启动模拟器：
  - `python manage.py start_simulation --dataset_dir data/raw --interval 0.5 --limit 20`
  - 输出样例：`Starting traffic simulation...`、`Reading ... Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv`、`Sent record 1: 0` ...
- 客户端脚本：
  - 合法路径：连续收到 5 条消息，`Schema valid: True`
  - 非法路径：连接失败 `InvalidStatus`

## 风险与依赖
- Redis：`127.0.0.1:6379` 必须可达（`settings.py:147-154`）
- 推理依赖：`torch` 与 `pandas`（`traffic_monitor/services/inference_service.py:77-83`）；异常时消费者将下发错误消息但不阻断数据流

## 数据源清单（data/raw）
- `data/raw/Monday-WorkingHours.pcap_ISCX.csv`
- `data/raw/Tuesday-WorkingHours.pcap_ISCX.csv`
- `data/raw/Wednesday-workingHours.pcap_ISCX.csv`
- `data/raw/Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv`
- `data/raw/Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv`
- `data/raw/Friday-WorkingHours-Morning.pcap_ISCX.csv`
- `data/raw/Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv`
- `data/raw/Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv`

## 总结
- 阶段二已通过验收，满足进入前端集成（阶段三）的条件。前端可订阅 `ws://127.0.0.1:8000/ws/traffic/`，渲染 `raw_data` 与 `prediction` 字段。
