# agent/myutils/config_handler.py
import yaml
import sys
from pathlib import Path

# 先把自己的根目录搞定，确保能找到 path_tool
# 获取当前文件 (config_handler.py) 的位置
file_path = Path(__file__).resolve()
# 向上找 3 级到 newcode 根目录 (config_handler.py 在 agent/myutils/ 下)
project_root = file_path.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# 现在安全地导入 path_tool
from agent.myutils.path_tool import get_abs_path

def load_rag_config(config_path: str = None, encoding: str = "utf-8") -> dict:
    if config_path is None:
        config_path = get_abs_path("config/rag.yml") # 建议用正斜杠，Windows也兼容
    with open(config_path, encoding=encoding) as f:
        return yaml.load(f, Loader=yaml.FullLoader)

def load_chroma_config(config_path: str = None, encoding: str = "utf-8") -> dict:
    if config_path is None:
        config_path = get_abs_path("config/chroma.yml")
    with open(config_path, encoding=encoding) as f:
        return yaml.load(f, Loader=yaml.FullLoader)

def load_prompts_config(config_path: str = None, encoding: str = "utf-8") -> dict:
    if config_path is None:
        config_path = get_abs_path("config/prompts.yml")
    with open(config_path, encoding=encoding) as f:
        return yaml.load(f, Loader=yaml.FullLoader)

def load_agent_config(config_path: str = None, encoding: str = "utf-8") -> dict:
    if config_path is None:
        config_path = get_abs_path("config/agent.yml")
    with open(config_path, encoding=encoding) as f:
        return yaml.load(f, Loader=yaml.FullLoader)

# 实例化配置 (这里是安全的，因为上面没有循环导入)
rag_conf = load_rag_config()
chroma_conf = load_chroma_config()
prompts_conf = load_prompts_config()
agent_conf = load_agent_config()
