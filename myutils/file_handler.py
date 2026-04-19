# agent/myutils/file_handler.py
import sys
from pathlib import Path

# ---------------- 路径锚点 ----------------
file_path = Path(__file__).resolve()
project_root = file_path.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))
# ------------------------------------------

import os
import hashlib
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader

# 修正了这里的导入路径
from agent.myutils.logger_handler import logger


def get_file_md5_hex(file_path: str) -> str:
    if not os.path.exists(file_path):
        logger.error(f"文件不存在: {file_path}")
        return
    if not os.path.isfile(file_path):
        logger.error(f"文件不是普通文件: {file_path}")
        return
    md5_obj = hashlib.md5()
    chunk_size = 4096
    try:
        with open(file_path, "rb") as f:
            while chunk := f.read(chunk_size):
                md5_obj.update(chunk)

        md5_hex = md5_obj.hexdigest()
        return md5_hex
    except Exception as e:
        logger.error(f"计算文件 {file_path} 的 md5 值时出错: {str(e)}")
        return None


def listdir_with_allowed_type(dir_path: str, allowed_types: tuple[str]):
    files = []
    if not os.path.isdir(dir_path):
        logger.error(f"目录不存在: {dir_path}")
    for f in os.listdir(dir_path):
        if f.endswith(allowed_types):
            files.append(os.path.join(dir_path, f))
    return files


def pdf_loader(file_path: str, password: str = None) -> list[Document]:
    return PyPDFLoader(file_path, password=password).load()


def txt_loader(file_path: str, password: str = None) -> list[Document]:
    return TextLoader(file_path, encoding='utf-8').load()