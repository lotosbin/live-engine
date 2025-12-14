#!/usr/bin/env python3
"""
直播互动引擎测试脚本
用于模拟发送消息到Redis队列并验证引擎响应
"""

import json
import time
import redis
from engine import LiveEvent, REDIS_HOST, REDIS_PORT, EVENT_QUEUE, ACTION_QUEUE

def send_test_event(redis_client, event_type: str, live_id: str = "479747212557", data: dict = None):
    """发送测试事件到Redis队列"""
    event = LiveEvent(
        event_type=event_type,
        live_id=live_id,
        timestamp=int(time.time()),
        data=data or {}
    )
    event_data = event.model_dump_json()
    redis_client.rpush(EVENT_QUEUE, event_data)
    user_name = data.get('user_name', 'unknown') if data else 'unknown'
    print(f"发送事件: {event_type} from {user_name}")

def monitor_actions(redis_client, duration: int = 10):
    """监控动作队列输出"""
    print(f"监控动作队列 {duration} 秒...")
    start_time = time.time()
    
    while time.time() - start_time < duration:
        try:
            message = redis_client.blpop(ACTION_QUEUE, timeout=1)
            if message:
                _, action_data = message
                action = json.loads(action_data)
                print(f"收到动作: {action['action_type']} -> {action['target']}")
                if 'data' in action:
                    print(f"  数据: {action['data']}")
        except KeyboardInterrupt:
            break
    
    print("监控结束")

def test_scenarios(redis_client):
    """测试各种场景"""
    print("=== 开始测试场景 ===")
    
    # 场景1: 发送小心心礼物
    print("\n场景1: 发送小心心礼物")
    send_test_event(redis_client, "gift", "479747212557", {
        "user_name": "测试用户1",
        "gift_name": "小心心",
        "gift_count": 1
    })
    time.sleep(1)
    
    # 场景2: 发送鲜花礼物
    print("\n场景2: 发送鲜花礼物")
    send_test_event(redis_client, "gift", "479747212557", {
        "user_name": "测试用户2", 
        "gift_name": "鲜花",
        "gift_count": 1
    })
    time.sleep(1)
    
    # 场景3: 发送人气票礼物
    print("\n场景3: 发送人气票礼物")
    send_test_event(redis_client, "gift", "479747212557", {
        "user_name": "测试用户3",
        "gift_name": "人气票", 
        "gift_count": 5
    })
    time.sleep(1)
    
    # 场景4: 发送棒棒糖礼物
    print("\n场景4: 发送棒棒糖礼物")
    send_test_event(redis_client, "gift", "479747212557", {
        "user_name": "测试用户4",
        "gift_name": "棒棒糖",
        "gift_count": 3
    })
    time.sleep(1)
    
    # 场景5: 连续点赞（测试50次点赞触发僵尸）
    print("\n场景5: 连续点赞测试（发送55次点赞）")
    for i in range(55):
        send_test_event(redis_client, "like", "479747212557", {
            "user_name": "测试用户5",
            "count": 1
        })
        time.sleep(0.1)  # 快速发送
    
    print("\n=== 测试场景完成 ===")

if __name__ == "__main__":
    # 连接Redis
    redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    
    try:
        # 清空队列
        redis_client.delete(EVENT_QUEUE, ACTION_QUEUE)
        print("已清空测试队列")
        
        # 运行测试场景
        test_scenarios(redis_client)
        
        # 监控输出
        print("\n开始监控动作队列...")
        monitor_actions(redis_client, duration=15)
        
    except redis.ConnectionError:
        print("错误: 无法连接到Redis服务器，请确保Redis已启动")
    except Exception as e:
        print(f"测试过程中发生错误: {e}")
    finally:
        redis_client.close()