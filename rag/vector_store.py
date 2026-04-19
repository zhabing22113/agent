

# ... 后面是原来的代码 ...

# vector_store.py
import sys
from pathlib import Path

# ---------------- 路径设置 ----------------
file_path = Path(__file__).resolve()
project_root = file_path.parent.parent.parent
sys.path.insert(0, str(project_root))

# ---------------- 正常导入 ----------------
from langchain_chroma import Chroma
from agent.myutils.config_handler import chroma_conf  # 现在这里不会报错了
from agent.myutils.path_tool import get_abs_path
from agent.model.factory import embedding_model
from langchain_text_splitters import RecursiveCharacterTextSplitter
from agent.myutils.file_handler import pdf_loader, txt_loader, listdir_with_allowed_type, get_file_md5_hex
from agent.myutils.logger_handler import logger
import os

os.environ["CHROMA_TELEMETRY_ENABLED"] = "FALSE"

# ... 下面是你的 VectorStoreService 类 ...



class VectorStoreService(object):
    def __init__(self):
        self.vector_store = Chroma(
            collection_name=chroma_conf["collection_name"],
            embedding_function=embedding_model,
            persist_directory=get_abs_path(chroma_conf["persist_directory"]),
        )
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chroma_conf["chunk_size"],
            chunk_overlap=chroma_conf["chunk_overlap"],
            length_function=len,
            separators=chroma_conf["separators"],
        )

    def get_retriever(self):
        return self.vector_store.as_retriever(search_kwargs={"k": chroma_conf["k"]})

    def load_document(self):
        allow_files_path = listdir_with_allowed_type(
            get_abs_path(chroma_conf["data_path"]), 
            tuple(chroma_conf["allowed_types"])
        )
        
        for file_path in allow_files_path:
            md5_for_check = get_file_md5_hex(file_path)
            
            if self._check_md5_hex(md5_for_check):
                logger.info(f"File {file_path} has been loaded.")
                continue
            
            try:
                logger.info(f"Loading file {file_path}...")
                documents = self._get_file_document(file_path)
                
                if not documents:
                    logger.error(f"File {file_path} is empty.")
                    continue
                
                split_documents = self.splitter.split_documents(documents)
                
                if not split_documents:
                    logger.error(f"File {file_path} is empty after splitting.")
                    continue
                
                # ---------------- 核心修改：分批添加 ----------------
                batch_size = 10  # 阿里云限制每次最多 10 条
                for i in range(0, len(split_documents), batch_size):
                    batch = split_documents[i : i + batch_size]
                    logger.info(f"Processing batch {i//batch_size + 1}/{(len(split_documents)-1)//batch_size + 1}")
                    self.vector_store.add_documents(batch)
                # ----------------------------------------------------
                
                self._save_md5_hex(md5_for_check)
                logger.info(f"File {file_path} has been loaded successfully.")
            
            except Exception as e:
                logger.error(f"Error loading file {file_path}: {str(e)}", exc_info=True)
                continue

    # ---------------- 下面是辅助的私有静态方法 ----------------
    @staticmethod
    def _check_md5_hex(md5_for_check: str) -> bool:
        store_path = get_abs_path(chroma_conf["md5_hex_store"])
        if not os.path.exists(store_path):
            open(store_path, "w", encoding="utf-8").close()
            return False

        with open(store_path, "r", encoding="utf-8") as f:
            for line in f.readlines():
                line = line.strip()
                if line == md5_for_check:
                    return True
            return False

    @staticmethod
    def _save_md5_hex(md5_for_check: str) -> None:
        store_path = get_abs_path(chroma_conf["md5_hex_store"])
        with open(store_path, "a", encoding="utf-8") as f:
            f.write(md5_for_check + "\n")

    @staticmethod
    def _get_file_document(read_path: str) -> list:
        if read_path.endswith(".txt"):
            return txt_loader(read_path)
        elif read_path.endswith(".pdf"):
            return pdf_loader(read_path)
        else:
            return []
            


            

