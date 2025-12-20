import subprocess
import logging
import asyncio
import random
from typing import Optional

logger = logging.getLogger(__name__)

class VoiceAnnouncer:
    """macOS语音播报器，使用系统say命令"""
    
    def __init__(self, voice: str = "Tingting", rate: int = 200):
        """
        初始化语音播报器
        
        Args:
            voice: 语音类型，默认为Tingting（中文语音）
            rate: 语音速率，默认200
        """
        self.voice = voice
        self.rate = rate
    
    async def speak_async(self, text: str, priority: bool = False) -> bool:
        """
        异步语音播报
        
        Args:
            text: 要播报的文本
            priority: 是否优先播报（中断当前播报）
            
        Returns:
            bool: 播报是否成功
        """
        try:
            # 构建say命令
            cmd = [
                'say',
                '-v', self.voice,
                '-r', str(self.rate),
                text
            ]
            
            # 如果是优先播报，先停止当前播报
            if priority:
                try:
                    subprocess.run(['pkill', 'say'], check=False, capture_output=True)
                except Exception:
                    pass
            
            # 执行播报
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                logger.info(f"语音播报成功: {text}")
                return True
            else:
                logger.error(f"语音播报失败: {stderr.decode()}")
                return False
                
        except Exception as e:
            logger.error(f"语音播报异常: {e}")
            return False
    
    def speak(self, text: str, priority: bool = False) -> bool:
        """
        同步语音播报
        
        Args:
            text: 要播报的文本
            priority: 是否优先播报（中断当前播报）
            
        Returns:
            bool: 播报是否成功
        """
        try:
            # 如果是优先播报，先停止当前播报
            if priority:
                try:
                    subprocess.run(['pkill', 'say'], check=False, capture_output=True)
                except Exception:
                    pass
            
            # 构建say命令
            cmd = [
                'say',
                '-v', self.voice,
                '-r', str(self.rate),
                text
            ]
            
            # 执行播报
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"语音播报成功: {text}")
                return True
            else:
                logger.error(f"语音播报失败: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"语音播报异常: {e}")
            return False

# 创建全局语音播报器实例
voice_announcer = VoiceAnnouncer()

def speak_welcome(user_name: str) -> bool:
    """播报欢迎消息"""
    welcome_messages = [
        f"欢迎{user_name}进入直播间",
        f"欢迎进入直播间,不要连续点赞20下",
        f"欢迎{user_name}来到直播间，感谢支持",
        f"{user_name}来了，欢迎欢迎",
        f"欢迎新朋友{user_name}加入直播间",
        f"感谢{user_name}进入直播间",
        f"{user_name}欢迎来到直播间，点个关注不迷路",
        f"欢迎{user_name}，今天想看什么内容？",
        f"欢迎{user_name}进入，记得点赞关注哦",
        f"{user_name}来了，直播间因你更精彩"
    ]
    
    welcome_text = random.choice(welcome_messages)
    return voice_announcer.speak(welcome_text)

def speak_danmu(user_name: str, content: str) -> bool:
    """播报弹幕内容"""
    # 限制弹幕长度，避免播报过长
    if len(content) > 20:
        content = content[:20] + "..."
    
    danmu_text = f"{user_name}说：{content}"
    return voice_announcer.speak(danmu_text, priority=False)

def speak_notification(message: str, priority: bool = True) -> bool:
    """播报通知消息"""
    return voice_announcer.speak(message, priority=priority)

def speak_random_room_script() -> bool:
    """随机播报直播间话术"""
    room_scripts = [
        "感谢大家的陪伴，记得点点关注哦",
        "喜欢主播的内容请不要吝啬你的点赞",
        "新来的朋友们点点关注，主播带你了解更多精彩内容",
        "直播间福利多多，关注主播不迷路",
        "大家有什么想看的内容可以在评论区告诉我",
        "感谢送出礼物的朋友，你们的支持是主播的动力",
        "记得分享直播间给身边的朋友哦",
        "主播每天都会准时开播，欢迎大家常来",
        "点个关注，下次开播不错过",
        "有什么问题随时在评论区提问，主播会一一回复",
        "感谢大家的支持，主播会更加努力",
        "记得打开小铃铛，第一时间收到开播提醒",
        "喜欢主播的内容记得点赞收藏哦",
        "直播间互动起来，让气氛更热烈",
        "感谢每一位观众的陪伴和鼓励"
    ]
    
    script_text = random.choice(room_scripts)
    return voice_announcer.speak(script_text)