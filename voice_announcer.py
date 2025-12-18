import subprocess
import logging
import asyncio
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
    # welcome_text = f"欢迎{user_name}进入直播间"
    welcome_text = f"欢迎进入直播间,不要连续点赞50下"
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