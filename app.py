# ===================== 解决protobuf报错 =====================
import os
os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"
# ============================================================

import sys
from pathlib import Path

# ---------------- 路径设置 ----------------
file_path = Path(__file__).resolve()
project_root = file_path.parent.parent
sys.path.insert(0, str(project_root))

# ---------------- Streamlit 页面配置 ----------------
import streamlit as st
st.set_page_config(
    page_title="CS2智能助手",
    page_icon="🎮",
    layout="wide"
)

# ---------------- 导入你的Agent ----------------
from agent.react_agent import ReactAgent

# ---------------- 页面样式 ----------------
st.title("🎮 CS2智能助手")
st.divider()

# ---------------- 初始化会话（防止重复创建Agent） ----------------
if "agent" not in st.session_state:
    with st.spinner("正在初始化智能助手..."):
        st.session_state.agent = ReactAgent()

if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------- 展示历史消息 ----------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ---------------- 输入框 ----------------
user_input = st.chat_input("请输入你想了解的CS2问题...")

if user_input:
    # 1. 显示用户消息
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # 2. 调用Agent流式输出
    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_answer = ""

        # 流式响应
        for chunk in st.session_state.agent.execute_stream(user_input):
            full_answer += chunk
            placeholder.markdown(full_answer)

    # 3. 保存AI回答
    st.session_state.messages.append({"role": "assistant", "content": full_answer})
