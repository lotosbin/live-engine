# Live Engine
直播互动引擎

## 功能描述

从Redis localhost Event Queue读取消息，调用规则引擎根据消息类型进行处理，转换为游戏的action推送到Redis localhost的Action队列。

## 规则引擎
### 正面规则集
- **小心心**: 送一个苹果
- **鲜花**: 送一个消防斧
### 负面规则集
- **连续点赞50下**: 召唤一个僵尸(action-pz或action-mc)
- **人气票**: 召唤一个僵尸
- **棒棒糖**: 枪声事件

## 安装和运行

### 使用uv安装依赖
```bash
uv sync
```


### 运行引擎
```bash
uv run main.py
```

### 测试引擎
在另一个终端运行测试脚本：
```bash
uv run python test_engine.py
```

## 项目结构

```
engine/
├── main.py          # 主引擎代码
├── test_engine.py   # 测试脚本
├── pyproject.toml   # 项目配置
└── README.md        # 文档
```

## Redis队列

- **事件队列**: `Event` - 接收直播消息
- **动作队列**: `Action` - 输出游戏动作

## 消息格式

### 事件消息格式
```json
{"event_type": "like", "live_id": "479747212557", "timestamp": 1765718197, "data": {"user_name": "F\u2026\u2026", "count": 1}}
```
```json
{"event_type": "gift", "live_id": "479747212557", "timestamp": 1765718215, "data": {"user_name": "#\u72ec\u884c\u4fa0", "gift_name": "\u4eba\u6c14\u7968", "gift_count": 5}}
```

### 动作消息格式
```json
{
  "action_type": "动作类型(summon_zombie/give_apple/give_fire_axe/gunshot)",
  "target": "目标(action-pz或action-mc)",
  "timestamp": 时间戳,
  "data": {}
}
```