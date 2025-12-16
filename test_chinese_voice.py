#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from voice_announcer import VoiceAnnouncer
import subprocess

def test_available_voices():
    """测试可用的中文语音"""
    print("测试可用的中文语音...")
    
    # 获取所有中文语音
    result = subprocess.run(['say', '-v', '?'], capture_output=True, text=True)
    chinese_voices = []
    
    for line in result.stdout.split('\n'):
        if 'zh_CN' in line or 'Chinese' in line:
            voice_name = line.split()[0]
            chinese_voices.append(voice_name)
            print(f"找到中文语音: {voice_name}")
    
    return chinese_voices

def test_voice_with_text(voice_name, text):
    """测试指定语音播报文本"""
    print(f"测试语音 {voice_name} 播报: {text}")
    result = subprocess.run(['say', '-v', voice_name, text], capture_output=True)
    if result.returncode == 0:
        print(f"✓ {voice_name} 播报成功")
        return True
    else:
        print(f"✗ {voice_name} 播报失败: {result.stderr}")
        return False

def test_voice_announcer():
    """测试VoiceAnnouncer类"""
    print("\n测试VoiceAnnouncer类...")
    
    # 测试默认的Tingting语音
    announcer = VoiceAnnouncer()
    print(f"当前语音设置: {announcer.voice}")
    
    # 测试播报
    result = announcer.speak("这是中文语音测试")
    print(f"VoiceAnnouncer播报结果: {result}")
    
    # 测试欢迎播报
    from voice_announcer import speak_welcome
    result = speak_welcome("测试用户")
    print(f"欢迎播报结果: {result}")
    
    # 测试弹幕播报
    from voice_announcer import speak_danmu
    result = speak_danmu("张三", "主播好厉害")
    print(f"弹幕播报结果: {result}")

def main():
    print("=" * 50)
    print("中文语音测试")
    print("=" * 50)
    
    # 测试可用语音
    chinese_voices = test_available_voices()
    
    # 测试每个中文语音
    test_text = "你好，这是中文语音测试"
    for voice in chinese_voices[:3]:  # 只测试前3个
        test_voice_with_text(voice, test_text)
    
    # 测试VoiceAnnouncer类
    test_voice_announcer()
    
    print("\n" + "=" * 50)
    print("测试完成")

if __name__ == "__main__":
    main()