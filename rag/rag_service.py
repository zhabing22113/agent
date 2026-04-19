import sys
from pathlib import Path
from typing import List

# ---------------- 路径设置 ----------------
file_path = Path(__file__).resolve()
project_root = file_path.parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from agent.rag.vector_store import VectorStoreService
from agent.myutils.prompt_loader import load_rag_summarize_prompt
from langchain_core.prompts import PromptTemplate
from agent.model.factory import chat_model
from agent.myutils.logger_handler import logger  # 【优化1】接入项目统一日志


class RagSummarizeService(object):
    def __init__(self):
        try:
            self.vector_store_service = VectorStoreService()
            self.retriever = self.vector_store_service.get_retriever()
            self.prompt_text = load_rag_summarize_prompt()
            self.prompt_template = PromptTemplate.from_template(self.prompt_text)
            self.model = chat_model
            self.chain = self._init_chain()
            logger.info("RagSummarizeService 初始化成功")  # 【优化2】初始化成功日志
        except Exception as e:
            logger.error(f"RagSummarizeService 初始化失败: {e}")
            raise e

    def _init_chain(self):
        chain = self.prompt_template | self.model | StrOutputParser()
        return chain

    def retriever_docs(self, query: str) -> List[Document]:
        """【优化3】补充类型提示、日志和异常处理的向量检索方法"""
        try:
            logger.info(f"向量检索启动 | 查询词: {query}")
            docs = self.retriever.invoke(query)
            logger.info(f"向量检索完成 | 命中文档数: {len(docs)}")
            return docs
        except Exception as e:
            logger.error(f"向量检索失败 | 查询词: {query}, 错误: {e}")
            raise e

    def rag_summarize(self, query: str) -> str:
        """【优化4】核心RAG逻辑优化：文档拼接更简洁、加日志、防token超限"""
        try:
            # 1. 检索文档
            docs = self.retriever_docs(query)
            if not docs:
                logger.warning(f"向量检索未命中任何文档 | 查询词: {query}")
                return "抱歉，未检索到与该问题相关的参考资料。"

            # 2. 优化文档拼接：用enumerate替代手动count，更简洁
            context_parts = []
            for idx, doc in enumerate(docs):
                context_parts.append(f"【参考资料{idx}】:{doc.page_content}|参考元数据:{doc.metadata}")
            context = "\n".join(context_parts)

            # 3. （可选但实用）简单的字符数检查，防止token超限（可根据你的模型上下文窗口调整阈值）
            MAX_CONTEXT_CHARS = 8000
            if len(context) > MAX_CONTEXT_CHARS:
                logger.warning(f"参考资料过长（{len(context)}字符），已截断至{MAX_CONTEXT_CHARS}字符")
                context = context[:MAX_CONTEXT_CHARS] + "..."

            logger.info(f"RAG链启动 | 参考资料长度: {len(context)}字符")

            # 4. 调用模型生成总结
            result = self.chain.invoke({"context": context, "input": query})
            logger.info(f"RAG链执行成功 | 生成结果长度: {len(result)}字符")

            return result

        except Exception as e:
            logger.error(f"RAG总结失败 | 查询词: {query}, 错误: {e}")
            raise e


