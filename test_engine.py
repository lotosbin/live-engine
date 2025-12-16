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
    
    # 场景1: 用户进入直播间（测试欢迎语音播报）
    print("\n场景1: 用户进入直播间")
    send_test_event(redis_client, "member", "479747212557", {
        "user_name": "测试用户1",
        "user_id": "12345",
        "gender": "男"
    })
    time.sleep(3)  # 等待语音播报完成
    
    # 场景2: 用户发送弹幕（测试弹幕语音播报）
    print("\n场景2: 用户发送弹幕")
    send_test_event(redis_client, "chat", "479747212557", {
        "user_name": "测试用户2",
        "content": "主播好厉害！"
    })
    time.sleep(3)  # 等待语音播报完成
    
    # 场景3: 用户发送长弹幕（测试弹幕截断）
    print("\n场景3: 用户发送长弹幕")
    long_content = "这是一条非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常长的弹幕内容"
    send_test_event(redis_client, "chat", "479747212557", {
        "user_name": "测试用户3",
        "content": long_content
    })
    time.sleep(3)  # 等待语音播报完成
    
    # 场景4: 发送小心心礼物
    print("\n场景4: 发送小心心礼物")
    send_test_event(redis_client, "gift", "479747212557", {
        "user_name": "测试用户4",
        "gift_name": "小心心",
        "gift_count": 1
    })
    time.sleep(1)
    
    # 场景5: 发送鲜花礼物
    print("\n场景5: 发送鲜花礼物")
    send_test_event(redis_client, "gift", "479747212557", {
        "user_name": "测试用户5", 
        "gift_name": "鲜花",
        "gift_count": 1
    })
    time.sleep(1)
    
    # 场景6: 发送人气票礼物
    print("\n场景6: 发送人气票礼物")
    send_test_event(redis_client, "gift", "479747212557", {
        "user_name": "测试用户6",
        "gift_name": "人气票", 
        "gift_count": 5
    })
    time.sleep(1)
    
    # 场景7: 发送棒棒糖礼物
    print("\n场景7: 发送棒棒糖礼物")
    send_test_event(redis_client, "gift", "479747212557", {
        "user_name": "测试用户7",
        "gift_name": "棒棒糖",
        "gift_count": 3
    })
    time.sleep(1)
    
    # 场景8: 发送其他礼物（测试随机召唤僵尸）
    print("\n场景8: 发送其他礼物（测试随机召唤僵尸）")
    other_gifts = ["跑车", "火箭", "飞机", "啤酒", "咖啡"]
    for i, gift_name in enumerate(other_gifts):
        send_test_event(redis_client, "gift", "479747212557", {
            "user_name": f"测试用户{8+i}",
            "gift_name": gift_name,
            "gift_count": 1
        })
        time.sleep(1)
    
    # 场景9: 连续点赞（测试50次点赞触发僵尸）
    print("\n场景9: 连续点赞测试（发送55次点赞）")
    for i in range(55):
        send_test_event(redis_client, "like", "479747212557", {
            "user_name": "测试用户13",
            "count": 1
        })
        time.sleep(0.1)  # 快速发送
    
    print("\n=== 测试场景完成 ===")

def test_voice_announcement():
    """测试语音播报功能"""
    print("=== 开始测试语音播报功能 ===")
    
    try:
        from voice_announcer import speak_welcome, speak_danmu
        
        # 测试欢迎播报
        print("\n测试欢迎播报...")
        result = speak_welcome("语音测试用户")
        print(f"欢迎播报结果: {result}")
        time.sleep(3)
        
        # 测试弹幕播报
        print("\n测试弹幕播报...")
        result = speak_danmu("弹幕测试用户", "这是一条测试弹幕")
        print(f"弹幕播报结果: {result}")
        time.sleep(3)
        
        # 测试长弹幕播报
        print("\n测试长弹幕播报...")
        long_content = "这是一条非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常长的弹幕内容"
        result = speak_danmu("长弹幕测试用户", long_content)
        print(f"长弹幕播报结果: {result}")
        time.sleep(3)
        
        print("\n=== 语音播报功能测试完成 ===")
        
    except Exception as e:
        print(f"语音播报测试失败: {e}")

def test_random_zombie_summoning(redis_client):
    """测试随机召唤僵尸功能"""
    print("=== 开始测试随机召唤僵尸功能 ===")
    
    # 测试多种其他礼物触发随机召唤
    test_gifts = [
        {"gift_name": "跑车", "user_name": "土豪用户"},
        {"gift_name": "火箭", "user_name": "VIP用户"},
        {"gift_name": "飞机", "user_name": "普通用户"},
        {"gift_name": "啤酒", "user_name": "休闲用户"},
        {"gift_name": "咖啡", "user_name": "上班族用户"}
    ]
    
    for i, gift in enumerate(test_gifts):
        print(f"\n测试礼物 {i+1}: {gift['gift_name']}")
        send_test_event(redis_client, "gift", "479747212557", {
            "user_name": gift['user_name'],
            "gift_name": gift['gift_name'],
            "gift_count": 1
        })
        time.sleep(2)  # 等待处理完成
    
    print("\n=== 随机召唤僵尸功能测试完成 ===")

if __name__ == "__main__":
    print("直播互动引擎测试脚本")
    print("=" * 50)
    
    # 首先测试语音播报功能（独立测试）
    print("\n1. 语音播报功能独立测试")
    test_voice_announcement()
    
    print("\n" + "=" * 50)
    
    # 连接Redis进行集成测试
    redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    
    try:
        # 清空队列
        redis_client.delete(EVENT_QUEUE, ACTION_QUEUE)
        print("2. 已清空测试队列")
        
        # 运行随机召唤僵尸测试
        print("\n3. 随机召唤僵尸功能测试")
        test_random_zombie_summoning(redis_client)
        
        # 监控输出
        print("\n开始监控动作队列...")
        monitor_actions(redis_client, duration=10)
        
        # 清空队列
        redis_client.delete(EVENT_QUEUE, ACTION_QUEUE)
        
        # 运行完整测试场景
        print("\n4. 完整功能测试场景")
        test_scenarios(redis_client)
        
        # 监控输出
        print("\n开始监控动作队列...")
        monitor_actions(redis_client, duration=20)
        
    except redis.ConnectionError:
        print("错误: 无法连接到Redis服务器，请确保Redis已启动")
    except Exception as e:
        print(f"测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        redis_client.close()
    
    print("\n" + "=" * 50)
    print("所有测试完成！")