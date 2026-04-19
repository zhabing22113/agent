# CS2 智能助手 Agent

基于 React Agent 架构的 CS2 智能助手，支持 RAG 检索、运势占卜、用户记录查询等多工具调度。

## 功能特性

- **React Agent 架构**：基于 LangChain Agent 框架，支持多工具调度
- **RAG 智能问答**：从向量库检索 CS2 相关资料并智能总结
- **多工具能力**：
  - `rag_summarize`: 知识库检索与总结
  - `get_luck`: 运势占卜
  - `get_city`: 随机获取城市
  - `get_user_id`: 随机获取用户 ID
  - `get_current_month`: 随机获取月份
  - `get_user_usage_records`: 查询用户使用记录
  - `fill_context_for_report`: 报告生成上下文注入
- **流式输出**：支持流式响应，提升用户体验
- **日志系统**：完整的日志记录与追踪
- **中间件支持**：工具调用监控、日志记录、提示词切换

## 项目结构

```
agent/
├── app.py                     # Streamlit Web 应用入口
├── react_agent.py            # React Agent 核心类
├── agenttool/
│   ├── tools.py             # 自定义工具集
│   └── middleware.py      # 中间件（工具调用监控等
├── model/
│   └── factory.py         # 模型工厂（ChatModel、Embedding）
├── rag/
│   ├── rag_service.py     # RAG 总结服务
│   └── vector_store.py    # 向量存储服务
├── myutils/
│   ├── config_handler.py  # 配置文件加载
│   ├── file_handler.py    # 文件处理工具
│   ├── logger_handler.py  # 日志处理器
│   ├── path_tool.py       # 路径工具
│   └── prompt_loader.py   # 提示词加载器
├── config/
│   ├── agent.yml          # Agent 配置
│   ├── chroma.yml         # Chroma 配置
│   ├── prompts.yml       # 提示词配置
│   └── rag.yml           # RAG 配置
├── prompts/
│   ├── main_prompt.txt    # 主提示词
│   ├── rag_summarize.txt # RAG 总结提示词
│   └── report_summarize.txt # 报告总结提示词
├── data/
│   └── external/         # 外部数据（TXT 知识库、records.csv）
├── logs/                # 日志文件
├── chroma_db/           # Chroma 向量数据库
└── md5.txt             # 已上传文件 MD5 记录
```

## 技术栈

| 组件 | 技术 |
|------|------|
| Agent 框架 | LangChain |
| LLM | 通义千问（Qwen3-max） |
| Embedding | DashScope text-embedding-v4 |
| 向量数据库 | Chroma |
| Web 框架 | Streamlit |

## 快速开始

### 1. 安装依赖

```bash
pip install streamlit langchain langchain-community langchain-chroma dashscope pyyaml
```

### 2. 配置 API Key

确保环境变量中配置了通义千问的 API Key（DashScope）。

### 3. 启动服务

```bash
cd agent
streamlit run app.py
```

在聊天界面输入问题，Agent 会自动识别需求并调度对应工具完成响应。

## 核心模块说明

### ReactAgent（react_agent.py）

基于 LangChain create_agent 构建的智能体：

- 加载系统提示词定义角色与思考流程
- 注册工具集与中间件
- 提供流式响应接口
- 防止重复输出处理

### Tools（agenttool/tools.py）

自定义工具集，每个工具定义：

- 入参、出参严格规范
- 专属功能描述
- 统一的异常处理

### RagSummarizeService（rag/rag_service.py）

RAG 服务核心：

- 从 Chroma 向量库检索相关文档
- 拼接上下文并调用 LLM 总结
- 防 Token 超限保护
- 完整的日志记录

### 工具说明

| 工具 | 功能 |
|------|------|
| rag_summarize | 从向量库检索并总结 CS2 资料 |
| get_luck | 占卜指定日期是否适合打 CS2 |
| get_city | 随机返回北京/上海/广州/深圳 |
| get_user_id | 随机返回用户 ID（001-009） |
| get_current_month | 随机返回 2025 年各月份 |
| get_user_usage_records | 查询用户使用记录（从 records.csv） |
| fill_context_for_report | 报告生成上下文注入 |

## 配置说明

### agent.yml

```yaml
chat_model_name: "qwen3-max"
embedding_model_name: "text-embedding-v4"
external_data_path: data/external/records.csv
```

### rag.yml

```yaml
chat_model_name: qwen3-max
embedding_model_name: text-embedding-v4
```

## 使用示例

### 知识库查询

```
用户：什么是沙鹰？
```
Agent 会调用 rag_summarize 工具从向量库检索相关资料并总结。

### 运势占卜

```
用户：2026-04-20 适合打 CS2 吗？
```
Agent 调用 get_luck 工具返回运势。

### 用户记录查询

```
用户：查询用户 001 在 2025-01 的使用记录
```
Agent 调用 get_user_usage_records 工具从 records.csv 查询数据。
