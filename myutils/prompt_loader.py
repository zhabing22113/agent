import sys
from pathlib import Path

# ---------------- 路径设置（完全匹配你的目录结构） ----------------
file_path = Path(__file__).resolve()
# prompt_loader.py 在 agent/myutils/ 下，往上2层到 agent/ 目录
agent_root = file_path.parent.parent
sys.path.insert(0, str(agent_root.parent))  # 把 newcode 加入路径，保证模块导入

from agent.myutils.config_handler import prompts_conf
from agent.myutils.path_tool import get_abs_path
from agent.myutils.logger_handler import logger

def load_system_prompt()->str:
    try:
        # 从 agent/ 目录拼接绝对路径，100%命中
        system_prompt_path = str(agent_root / prompts_conf["main_prompt_path"])
    except KeyError as e:
        logger.error(f"load_system_prompt 时出错，配置中缺少 main_prompt_path 键: {str(e)}")
        raise e
    
    try:
        return open(system_prompt_path,"r",encoding="utf-8").read()
    except Exception as e:
        logger.error(f"load_system_prompt 时出错，读取系统提示文件失败，文件路径: {system_prompt_path}，错误信息: {str(e)}")
        raise e

def load_rag_summarize_prompt()->str:
    try:
        rag_summarize_prompt_path = str(agent_root / prompts_conf["rag_summarize_prompt_path"])
    except KeyError as e:
        logger.error(f"load_rag_summarize_prompt 时出错，配置中缺少 rag_summarize_prompt_path 键: {str(e)}")
        raise e
    
    try:
        return open(rag_summarize_prompt_path,"r",encoding="utf-8").read()
    except Exception as e:
        logger.error(f"load_rag_summarize_prompt 时出错，读取文件失败，文件路径: {rag_summarize_prompt_path}，错误信息: {str(e)}")
        raise e
    
def load_report_prompt()->str:
    try:
        report_prompt_path = str(agent_root / prompts_conf["report_prompt_path"])
    except KeyError as e:
        logger.error(f"load_report_prompt 时出错，配置中缺少 report_prompt_path 键: {str(e)}")
        raise e
    
    try:
        return open(report_prompt_path,"r",encoding="utf-8").read()
    except Exception as e:
        logger.error(f"load_report_prompt 时出错，读取文件失败，文件路径: {report_prompt_path}，错误信息: {str(e)}")
        raise e