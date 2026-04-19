import sys
from pathlib import Path

# ---------------- 路径设置 ----------------
file_path = Path(__file__).resolve()
project_root = file_path.parent.parent
sys.path.insert(0, str(project_root))

from langchain.agents import create_agent
from agent.model.factory import chat_model,embedding_model
from agent.myutils.prompt_loader import load_system_prompt
from agent.agenttool.middleware import monitor_tool,log_before_model,report_prompt_switch
from agent.agenttool.tools import rag_summarize,get_city,get_luck,get_user_id,get_user_usage_records,get_current_month,fill_context_for_report


class ReactAgent:
    def __init__(self):
        self.agent = create_agent(
            model=chat_model,
            system_prompt=load_system_prompt(),
            tools=[rag_summarize, get_city, get_luck, get_user_id, get_user_usage_records, get_current_month, fill_context_for_report],
            middleware=[monitor_tool, log_before_model, report_prompt_switch],
        )

    def execute_stream(self, query: str):
        input_dict = {
            "messages": [
                {"role": "user", "content": query}
            ]
        }

        # 记录已经输出过的内容，防止重复
        outputted = set()

        for chunk in self.agent.stream(input_dict, stream_mode="values", context={"report": False}):
            messages = chunk["messages"]
            if not messages:
                continue
            
            latest = messages[-1]

            # 只输出 AI 消息
            if latest.type == "ai" and latest.content:
                content = latest.content.strip()
                # 空内容不输出
                if not content:
                    continue
                # 防止重复输出同一句话
                if content not in outputted:
                    outputted.add(content)
                    yield content + "\n"