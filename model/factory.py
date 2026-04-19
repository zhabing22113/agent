import sys
from pathlib import Path

# ---------------- 核心逻辑开始 ----------------
# 1. 获取当前文件 (vector_store.py) 的绝对路径
file_path = Path(__file__).resolve()

# 2. 向上找 2 级父目录：
# file_path.parent        -> rag 目录
# file_path.parent.parent -> agent 目录
# 我们需要再往上找 1 级到 newcode (因为 agent 在 newcode 下面)
# 所以总共是 .parent.parent.parent (如果 agent 在 newcode 下)
# 修正：根据结构 vector_store.py 在 newcode/agent/rag/ 下
# 所以：
# current: newcode/agent/rag/vector_store.py
# .parent -> newcode/agent/rag
# .parent -> newcode/agent
# .parent -> newcode (项目根目录！我们需要的就是这个)
project_root = file_path.parent.parent.parent

# 3. 将项目根目录加入 Python 的搜索路径列表的最前面
sys.path.insert(0, str(project_root))
# ---------------- 核心逻辑结束 ----------------

# 现在可以正常导入了，Python 会去 newcode 下面找 agent 文件夹
from agent.myutils.config_handler import chroma_conf
from agent.myutils.path_tool import get_abs_path

# ... 其他你的 import 代码

from abc import ABC, abstractmethod
from typing import Optional
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.embeddings import Embeddings
from langchain_community.chat_models.tongyi import BaseChatModel
from agent.myutils.config_handler import rag_conf


class BaseModelFactory(ABC):
    @abstractmethod
    def generator(self)->Optional[Embeddings|BaseChatModel]:
        pass

class ChatModelFactory(BaseModelFactory):
    def generator(self)->Optional[BaseChatModel]:
        return ChatTongyi(model=rag_conf["chat_model_name"])
    
class EmbeddingModelFactory(BaseModelFactory):
    def generator(self)->Optional[Embeddings]:
        return DashScopeEmbeddings(model=rag_conf["embedding_model_name"])
    
chat_model=ChatModelFactory().generator()
embedding_model=EmbeddingModelFactory().generator()
