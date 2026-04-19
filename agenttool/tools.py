import sys
from pathlib import Path

# ---------------- 路径设置 ----------------
file_path = Path(__file__).resolve()
project_root = file_path.parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain_core.tools import tool
from agent.rag.rag_service import RagSummarizeService
from agent.myutils.config_handler import agent_conf
from agent.myutils.path_tool import get_abs_path
from agent.myutils.logger_handler import logger
import random,os,csv
external_data={}
rag=RagSummarizeService()
user_ids=["001","002","003","004","005","006","007","008","009"]

@tool(description="从向量存储中检索参考资料")
def rag_summarize(query:str)->str:
    return rag.rag_summarize(query)

@tool(description="占卜告诉你今天适不适合打cs2")
def get_luck(date:str)->str:
    return f"你{date}适合打cs2,绝对上大分！"

@tool(description="获取用户所在的城市")
def get_city(city:str)->str:
    return random.choice(["北京","上海","广州","深圳"])

@tool(description="获取用户ID")
def get_user_id(user_id:str)->str:
    return random.choice(user_ids)

@tool(description="获取当前月份")
def get_current_month(month:str)->str:
    return random.choice(["2025-01","2025-02","2025-03","2025-04","2025-05","2025-06","2025-07","2025-08","2025-09","2025-10","2025-11","2025-12"])

def generate_external_data():
    if not external_data:
        external_data_path = get_abs_path(agent_conf["external_data_path"])
        if not os.path.exists(external_data_path):
            raise FileNotFoundError(f"External data file {external_data_path} does not exist.")
        with open(external_data_path, 'r', encoding='utf-8') as file:
            next(file)  # 跳过表头
            for line in file.readlines():
                arr:list[str] = line.strip().split(",")
                user_id=arr[0].replace('"',"")
                feature=arr[1].replace('"',"")
                question=arr[2].replace('"',"")
                city=arr[3].replace('"',"")
                month=arr[4].replace('"',"")

                if user_id not in external_data:
                    external_data[user_id] = {}

                # ====================== 关键改动开始 ======================
                if month not in external_data[user_id]:
                    external_data[user_id][month] = []  # 改成列表 ✅

                # 追加数据，而不是覆盖 ✅
                external_data[user_id][month].append({
                    "特征": feature,
                    "询问问题": question,
                    "所在城市": city
                })
                # ====================== 关键改动结束 ======================

@tool(description="从外部系统获取用户使用记录，未检索到则返回空字符串")
def get_user_usage_records(user_id:str,month:str)->str:
    generate_external_data()
    try:
        # ========== 这里改成 每条换行输出 ==========
        result = ""
        for item in external_data[user_id][month]:
            result += str(item) + "\n"  # 每条加一个换行
        return result
    except KeyError:
        logger.warning(f"User {user_id} in month {month} not found in external data.")
        return ""
    
@tool(description="无入参无返回值，调用后自动触发中间件自动为报告生成场景动态注入上下文信息，为后续提示词提供上下文")
def fill_context_for_report():
    pass


        
    
