import logging
from engine import LiveEngine

# 配置日志
logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    engine = LiveEngine()
    engine.start()