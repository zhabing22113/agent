import sys
from pathlib import Path

# ---------------- 路径设置 ----------------
file_path = Path(__file__).resolve()
project_root = file_path.parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain.agents.middleware import wrap_tool_call, before_model, dynamic_prompt, ModelRequest
from langchain.tools.tool_node import ToolCallRequest
from typing import Callable
from langchain_core.messages import ToolMessage
from langgraph.types import Command
from agent.myutils.logger_handler import logger
from langchain.agents import AgentState
from langgraph.runtime import Runtime
from agent.myutils.prompt_loader import load_rag_summarize_prompt, load_report_prompt, load_system_prompt


@wrap_tool_call
def monitor_tool(
    request: ToolCallRequest,
    handler: Callable[[ToolCallRequest], ToolMessage | Command]
) -> ToolMessage | Command:
    """
    工具调用监控中间件：
    1. 记录工具调用的名称和参数
    2. 记录工具执行结果（成功/失败）
    3. 识别 fill_context_for_report 工具，自动切换报告生成模式
    """
    tool_name = request.tool_call["name"]
    tool_args = request.tool_call["args"]

    # 【优化1】用分隔线和清晰的日志结构，替代旧的前缀
    logger.info("-" * 45)
    logger.info(f"工具调用 -> 名称: {tool_name}")
    logger.info(f"工具调用 -> 参数: {tool_args}")

    try:
        result = handler(request)
        logger.info(f"工具执行 -> 成功: {tool_name}")

        # 【保留原有逻辑】识别报告生成工具，切换模式
        if tool_name == "fill_context_for_report":
            request.runtime.context["report"] = True
            logger.info("模式切换 -> 已激活报告生成模式")

        return result
    except Exception as e:
        logger.error(f"工具执行 -> 失败: {tool_name}, 错误: {e}")
        raise e


@before_model
def log_before_model(
    state: AgentState,
    runtime: Runtime,
):
    """
    模型调用前日志中间件：
    1. 记录当前消息链长度
    2. 记录最新一条消息的摘要（避免打印整个state导致日志过长）
    """
    msg_count = len(state["messages"])
    
    # 【优化2】只打印最后一条消息的前60字符，彻底去掉冗余的全量state打印
    if state["messages"]:
        last_msg_content = state["messages"][-1].content.strip()
        # 超长消息截断显示
        display_msg = last_msg_content[:60] + "..." if len(last_msg_content) > 60 else last_msg_content
    else:
        display_msg = "无内容"

    logger.info(f"模型调用 -> 消息数: {msg_count} | 最新输入: {display_msg}")
    return None


@dynamic_prompt
def report_prompt_switch(request: ModelRequest):
    """
    动态提示词切换中间件：
    1. 检查 runtime.context 中的 report 标志
    2. 标志为 True 时加载报告生成提示词，否则加载默认系统提示词
    """
    is_report = request.runtime.context.get("report", False)
    
    # 【优化3】用DEBUG级别记录提示词切换（默认不显示，排查问题时开DEBUG）
    if is_report:
        logger.debug("提示词切换 -> 使用报告生成专用提示词")
        return load_report_prompt()
    
    logger.debug("提示词切换 -> 使用默认系统提示词")
    return load_system_prompt()
