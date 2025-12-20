#!/usr/bin/env python3
"""
测试定时直播间话术播报功能
"""

import time
import threading
import logging
from voice_announcer import speak_random_room_script

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TestScheduledRoomScriptAnnouncer:
    """测试用的定时直播间话术播报器"""

    def __init__(self, interval_seconds=10):  # 默认10秒间隔用于测试
        self.running = False
        self.thread = None
        self.interval_seconds = interval_seconds

    def start(self):
        """启动定时任务"""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._announce_loop, daemon=True)
            self.thread.start()
            logger.info(f"定时直播间话术播报器已启动，间隔{self.interval_seconds}秒")

    def stop(self):
        """停止定时任务"""
        self.running = False
        if self.thread:
            self.thread.join()
        logger.info("定时直播间话术播报器已停止")

    def _announce_loop(self):
        """定时循环播报直播间话术"""
        while self.running:
            try:
                # 等待指定时间
                for _ in range(self.interval_seconds):
                    if not self.running:
                        break
                    time.sleep(1)

                if not self.running:
                    break

                # 播报随机直播间话术
                try:
                    speak_random_room_script()
                    logger.info("定时播报了直播间话术")
                except Exception as e:
                    logger.error(f"定时播报直播间话术失败: {e}")

            except Exception as e:
                logger.error(f"定时直播间话术播报器出错: {e}")
                time.sleep(10)  # 出错后等待10秒再重试


def main():
    """主函数"""
    print("开始测试定时直播间话术播报功能...")
    print("将每10秒播报一次话术，测试30秒后自动停止")
    
    # 创建测试播报器
    announcer = TestScheduledRoomScriptAnnouncer(interval_seconds=10)
    
    # 启动播报器
    announcer.start()
    
    # 运行30秒后停止
    time.sleep(30)
    
    # 停止播报器
    announcer.stop()
    
    print("测试完成！")


if __name__ == "__main__":
    main()