import json
import logging
import random
import time
import threading
from typing import Dict, Any, List

import redis
from pydantic import BaseModel
from voice_announcer import speak_welcome, speak_danmu, speak_notification, speak_random_room_script

# 配置日志
logger = logging.getLogger(__name__)

# Redis配置
REDIS_HOST = 'localhost'
REDIS_PORT = 6379
EVENT_QUEUE = 'Event'
ACTION_QUEUE = 'Action'


# 消息类型定义
class LiveEvent(BaseModel):
    event_type: str
    live_id: str
    timestamp: int
    data: Dict[str, Any] = {}


class GameAction(BaseModel):
    action_type: str
    target: str  # 'action-pz' 或 'action-mc'
    timestamp: float
    data: Dict[str, Any] = {}


class RuleEngine:
    """规则引擎，处理直播消息并转换为游戏动作"""

    def __init__(self):
        self.like_count = 0
        self.like_reset_time = time.time()
        self.action_targets = ['action-pz']

    def process_event(self, event: LiveEvent) -> List[GameAction]:
        """处理单个事件，返回生成的游戏动作列表"""
        actions = []
        current_time = time.time()

        if event.event_type == 'like':
            self.like_count += event.data.get('count', 1)

            # 如果超过30秒没有点赞，重置计数
            if current_time - self.like_reset_time > 30:
                self.like_count = event.data.get('count', 1)
                self.like_reset_time = current_time

            # 连续点赞20下召唤僵尸
            if self.like_count >= 20:
                target = random.choice(self.action_targets)
                actions.append(GameAction(
                    action_type='summon_zombie',
                    target=target,
                    timestamp=current_time,
                    data={'triggered_by': f"{event.data.get('user_name', 'unknown')} likes ({self.like_count})"}
                ))
                self.like_count = 0
                self.like_reset_time = current_time

        elif event.event_type == 'member':
            # 进入直播间送苹果
            user_name = event.data.get('user_name', 'unknown')
            target = random.choice(self.action_targets)
            actions.append(GameAction(
                action_type='give_apple',
                target=target,
                timestamp=current_time,
                data={'from_user': user_name, 'gift_count': 1, 'reason': 'enter_room'}
            ))
            logger.info(f"{user_name} 进入直播间，送苹果")
            
            # 播报欢迎消息
            try:
                speak_welcome(user_name)
            except Exception as e:
                logger.error(f"欢迎语音播报失败: {e}")

        elif event.event_type == 'chat':
            # 处理聊天弹幕
            user_name = event.data.get('user_name', 'unknown')
            content = event.data.get('content', '')
            logger.info(f"收到弹幕: {user_name}: {content}")
            
            # 播报弹幕内容
            try:
                speak_danmu(user_name, content)
            except Exception as e:
                logger.error(f"弹幕语音播报失败: {e}")

        elif event.event_type == 'gift':
            gift_name = event.data.get('gift_name', '')
            user_name = event.data.get('user_name', 'unknown')
            gift_count = event.data.get('gift_count', 1)

            # 根据礼物名称映射到不同动作
            if '小心心' in gift_name or '心' in gift_name:
                # 小心心送苹果
                target = random.choice(self.action_targets)
                actions.append(GameAction(
                    action_type='give_apple',
                    target=target,
                    timestamp=current_time,
                    data={'from_user': user_name, 'gift_count': gift_count}
                ))

            elif '鲜花' in gift_name:
                # 鲜花送消防斧
                target = random.choice(self.action_targets)
                actions.append(GameAction(
                    action_type='give_fire_axe',
                    target=target,
                    timestamp=current_time,
                    data={'from_user': user_name, 'gift_count': gift_count}
                ))

            elif '人气票' in gift_name:
                # 人气票召唤僵尸
                target = random.choice(self.action_targets)
                for _ in range(gift_count):  # 每张人气票召唤一个僵尸
                    actions.append(GameAction(
                        action_type='summon_zombie',
                        target=target,
                        timestamp=current_time,
                        data={'triggered_by': f'{user_name} popularity_ticket'}
                    ))

            elif '棒棒糖' in gift_name:
                # 棒棒糖枪声事件
                target = random.choice(self.action_targets)
                for _ in range(gift_count):  # 每个棒棒糖触发一次枪声
                    actions.append(GameAction(
                        action_type='gunshot',
                        target=target,
                        timestamp=current_time,
                        data={'from_user': user_name}
                    ))
            else:
                # 其他任意礼物随机召唤1-5个僵尸，1个概率最大，5个概率最小
                target = random.choice(self.action_targets)
                for _ in range(gift_count):  # 每个礼物触发一次召唤
                    # 使用加权随机：1个(40%), 2个(30%), 3个(20%), 4个(8%), 5个(2%)
                    zombie_count = random.choices([1, 2, 3, 4, 5], weights=[40, 30, 20, 8, 2])[0]
                    actions.append(GameAction(
                        action_type='summon_zombie',
                        target=target,
                        timestamp=current_time,
                        data={'triggered_by': f'{user_name} {gift_name}', 'zombie_count': zombie_count}
                    ))

        return actions


class ScheduledZombieSpawner:
    """定时僵尸生成器"""

    def __init__(self, redis_client):
        self.redis_client = redis_client
        self.running = False
        self.thread = None

    def start(self):
        """启动定时任务"""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._spawn_loop, daemon=True)
            self.thread.start()
            logger.info("定时僵尸生成器已启动")

    def stop(self):
        """停止定时任务"""
        self.running = False
        if self.thread:
            self.thread.join()
        logger.info("定时僵尸生成器已停止")

    def _spawn_loop(self):
        """定时循环生成僵尸"""
        while self.running:
            try:
                # 等待15分钟 (900秒)
                for _ in range(900):
                    if not self.running:
                        break
                    time.sleep(1)

                if not self.running:
                    break

                # 生成1-5个僵尸，使用加权随机
                zombie_count = random.choices([1, 2, 3, 4, 5], weights=[40, 30, 20, 8, 2])[0]

                # 发送5秒前的通知
                notification_message = f'⚠️ 警告：{zombie_count}个僵尸即将在5秒后到达！'
                notification_action = GameAction(
                    action_type='servermsg',
                    target='action-pz',
                    timestamp=time.time(),
                    data={'message': notification_message}
                )
                notification_data = notification_action.model_dump_json()
                self.redis_client.rpush(ACTION_QUEUE, notification_data)
                logger.info(f"发送定时僵尸召唤预警：{zombie_count}个僵尸")
                
                # 语音播报预警
                try:
                    voice_message = f"警告，{zombie_count}个僵尸即将在5秒后到达"
                    speak_notification(voice_message)
                except Exception as e:
                    logger.error(f"语音播报预警失败: {e}")

                # 等待5秒
                time.sleep(5)

                if not self.running:
                    break

                # 生成僵尸
                spawn_action = GameAction(
                    action_type='summon_zombie',
                    target='action-pz',
                    timestamp=time.time(),
                    data={
                        'triggered_by': '定时任务',
                        'zombie_count': zombie_count
                    }
                )
                spawn_data = spawn_action.model_dump_json()
                self.redis_client.rpush(ACTION_QUEUE, spawn_data)
                logger.info(f"定时任务生成了{zombie_count}个僵尸")

            except Exception as e:
                logger.error(f"定时僵尸生成器出错: {e}")
                time.sleep(10)  # 出错后等待10秒再重试


class ScheduledRoomScriptAnnouncer:
    """定时直播间话术播报器"""

    def __init__(self):
        self.running = False
        self.thread = None

    def start(self):
        """启动定时任务"""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._announce_loop, daemon=True)
            self.thread.start()
            logger.info("定时直播间话术播报器已启动")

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
                # 等待5分钟 (300秒)
                for _ in range(300):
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


class LiveEngine:
    """直播互动引擎主类"""

    def __init__(self):
        self.redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
        self.rule_engine = RuleEngine()
        self.running = False
        self.zombie_spawner = ScheduledZombieSpawner(self.redis_client)
        self.script_announcer = ScheduledRoomScriptAnnouncer()

    def start(self):
        """启动引擎"""
        logger.info("启动直播互动引擎...")
        self.running = True

        # 启动定时僵尸生成器
        self.zombie_spawner.start()
        
        # 启动定时直播间话术播报器
        self.script_announcer.start()

        try:
            while self.running:
                try:
                    # 从Redis队列获取消息
                    message = self.redis_client.blpop(EVENT_QUEUE, timeout=1)
                    if message:
                        _, event_data = message
                        event = LiveEvent(**json.loads(event_data))
                        user_name = event.data.get('user_name', 'unknown')
                        logger.info(f"处理事件: {event.event_type} from {user_name}")

                        # 通过规则引擎处理事件
                        actions = self.rule_engine.process_event(event)

                        # 将生成的动作推送到动作队列
                        for action in actions:
                            action_data = action.model_dump_json()
                            self.redis_client.rpush(ACTION_QUEUE, action_data)
                            logger.info(f"推送动作: {action.action_type} to {action.target}")

                except redis.RedisError as e:
                    logger.error(f"Redis错误: {e}")
                    time.sleep(1)

        except KeyboardInterrupt:
            logger.info("收到停止信号，正在关闭引擎...")
        finally:
            self.stop()

    def stop(self):
        """停止引擎"""
        self.running = False

        # 停止定时僵尸生成器
        self.zombie_spawner.stop()
        
        # 停止定时直播间话术播报器
        self.script_announcer.stop()

        self.redis_client.close()
        logger.info("直播互动引擎已停止")
