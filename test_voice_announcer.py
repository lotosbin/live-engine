#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import asyncio
import time
from voice_announcer import VoiceAnnouncer, speak_welcome, speak_danmu

def test_voice_announcer():
    """测试语音播报器基本功能"""
    print("开始测试语音播报器...")
    
    # 创建语音播报器实例
    announcer = VoiceAnnouncer()
    
    # 测试基本播报
    print("测试基本播报功能...")
    result = announcer.speak("这是一个测试语音播报")
    print(f"基本播报结果: {result}")
    
    # 测试欢迎播报
    print("测试欢迎播报功能...")
    result = speak_welcome("张三")
    print(f"欢迎播报结果: {result}")
    
    # 测试弹幕播报
    print("测试弹幕播报功能...")
    result = speak_danmu("李四", "主播好厉害！")
    print(f"弹幕播报结果: {result}")
    
    # 测试长弹幕截断
    print("测试长弹幕截断功能...")
    long_content = "这是一条非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常长的弹幕内容"
    result = speak_danmu("王五", long_content)
    print(f"长弹幕播报结果: {result}")
    
    time.sleep(2)  # 等待播报完成

async def test_async_voice_announcer():
    """测试异步语音播报功能"""
    print("开始测试异步语音播报器...")
    
    # 创建语音播报器实例
    announcer = VoiceAnnouncer()
    
    # 测试异步播报
    print("测试异步播报功能...")
    result = await announcer.speak_async("这是一个异步测试语音播报")
    print(f"异步播报结果: {result}")
    
    # 测试优先播报
    print("测试优先播报功能...")
    # 先启动一个长时间播报
    asyncio.create_task(announcer.speak_async("这是一个长时间播报测试，用于测试优先播报功能"))
    await asyncio.sleep(0.5)  # 等待一小段时间
    
    # 然后进行优先播报
    result = await announcer.speak_async("这是优先播报消息", priority=True)
    print(f"优先播报结果: {result}")
    
    await asyncio.sleep(2)  # 等待播报完成

def test_multiple_announcements():
    """测试多条播报"""
    print("开始测试多条播报...")
    
    test_cases = [
        ("欢迎", "张三", speak_welcome),
        ("弹幕", ("李四", "主播好棒！"), speak_danmu),
        ("弹幕", ("王五", "666666"), speak_danmu),
        ("弹幕", ("赵六", "这个游戏真好玩"), speak_danmu),
    ]
    
    for test_name, args, func in test_cases:
        print(f"测试{test_name}播报...")
        if isinstance(args, tuple):
            result = func(*args)
        else:
            result = func(args)
        print(f"{test_name}播报结果: {result}")
        time.sleep(1)  # 每条播报间隔1秒

def main():
    """主测试函数"""
    print("=" * 50)
    print("语音播报功能测试")
    print("=" * 50)
    
    try:
        # 基本功能测试
        test_voice_announcer()
        
        print("\n" + "=" * 50)
        
        # 多条播报测试
        test_multiple_announcements()
        
        print("\n" + "=" * 50)
        
        # 异步功能测试
        print("开始异步功能测试...")
        asyncio.run(test_async_voice_announcer())
        
        print("\n" + "=" * 50)
        print("所有测试完成！")
        
    except Exception as e:
        print(f"测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()