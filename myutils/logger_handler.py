import sys
from pathlib import Path

# ---------------- 路径锚点 ----------------
file_path = Path(__file__).resolve()
project_root = file_path.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))
# ------------------------------------------

import logging
from datetime import datetime
import os

# 修正了这里的导入
from agent.myutils.path_tool import get_abs_path

# ====================== 【优化1】彻底屏蔽第三方库的冗余日志 ======================
os.environ["CHROMA_TELEMETRY_ENABLED"] = "false"  # 关闭ChromaDB遥测（telemetry：远程数据收集）
# 只显示WARNING及以上级别的第三方日志
logging.getLogger("chromadb").setLevel(logging.WARNING)
logging.getLogger("langchain").setLevel(logging.WARNING)
logging.getLogger("langgraph").setLevel(logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)  # 顺便屏蔽HTTP请求库的底层日志
# ==============================================================================

LOG_ROOT = get_abs_path("logs")
os.makedirs(LOG_ROOT, exist_ok=True)

# ====================== 【优化2】美化日志格式，更清晰易读 ======================
# 格式说明：时间 | 级别(对齐5字符) | 模块名 | 文件名:行号 | 消息
OPTIMIZED_LOG_FORMAT = logging.Formatter(
    fmt="%(asctime)s | %(levelname)-5s | %(module)-15s | %(filename)s:%(lineno)d | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"  # 去掉冗余的毫秒，更整洁
)
# 保留你原来的格式作为备选（如果需要切回，把下面的DEFAULT_LOG_FORMAT改回原来的即可）
DEFAULT_LOG_FORMAT = OPTIMIZED_LOG_FORMAT
# ==============================================================================


def get_logger(
        name: str = "agent",
        console_level: int = logging.INFO,
        file_level: int = logging.DEBUG,
        log_file: str = None,
) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False  # 【优化3】防止日志重复打印（propagate：日志传播）

    if logger.handlers:
        return logger

    # 控制台输出Handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_handler.setFormatter(DEFAULT_LOG_FORMAT)
    logger.addHandler(console_handler)

    # 文件输出Handler（按日期自动命名）
    if not log_file:
        log_file = os.path.join(LOG_ROOT, f"{name}_{datetime.now().strftime('%Y%m%d')}.log")

    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(file_level)
    file_handler.setFormatter(DEFAULT_LOG_FORMAT)
    logger.addHandler(file_handler)

    return logger


logger = get_logger()

