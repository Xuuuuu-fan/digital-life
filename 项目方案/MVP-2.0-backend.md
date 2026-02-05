针对您的需求，**Project Echo (回响计划) MVP 2.0** 将从一个简单的脚本升级为一个支持**多角色管理**、**动态记忆更新**和**网页交互**的完整全栈应用。

以下是 MVP 2.0 的详细项目方案：

---

### 🏗️ 1. 系统架构设计 (Architecture)

MVP 2.0 采用 **前后端分离** 架构，核心逻辑在于如何隔离不同“数字生命”的数据。

* **前端 (Frontend):** React + Tailwind CSS。提供多角色选择列表、聊天界面、文件上传（JSON/TXT）。
* **后端 (Backend):** Python (FastAPI/Flask)。处理业务逻辑、文件解析和模型调用。
* **数据库 (Database):**
* **关系型数据库 (SQLite/PostgreSQL):** 存储用户信息、数字生命角色元数据、聊天历史记录。
* **向量数据库 (ChromaDB/Milvus):** 存储每个角色的长期记忆（TXT 内容和 JSON 聊天片段）。


* **AI 引擎:** 使用 **LangChain** 或 **LlamaIndex** 驱动 RAG（检索增强生成）流程。

---

### 🗂️ 2. 核心功能实现逻辑

#### **功能一：多角色管理与隔离**

系统为每个“数字生命”分配一个唯一的 `bot_id`。

* **数据存储路径：**
* 向量库：`./data/vector_store/{bot_id}`
* 角色配置：`{ "bot_id": "Father", "nickname": "老爸", "personality_tags": ["严厉", "幽默"] }`


* **切换逻辑：** 前端选择不同角色时，后端自动切换向量库的检索路径。

#### **功能二：多源数据学习与补充 (JSON/TXT)**

* **JSON (聊天记录):**
* 解析器提取 `content` 和 `sender_id`。
* **语气学习：** 提取该角色最近的 100-200 条回复，作为 `Few-shot Examples` 注入 System Prompt，或通过 Llama-Factory 进行轻量化 LoRA 微调。
* **记忆提取：** 将每组对话（上下文+回复）存入该角色的向量库。


* **TXT (文档记忆):**
* 将日记、生平说明按 500 字为一个 Chunk 进行切片，存入向量库。


* **增量更新：** 支持多次上传。系统会执行 `upsert` 操作，不断往对应的 `bot_id` 向量库里添加新向量。

#### **功能三：历史记录持久化**

* 使用数据库存储每一条 `(bot_id, user_id, role, message, timestamp)`。
* 每次进入对话框，前端拉取该 `bot_id` 的历史记录，保持对话连贯。

---

### 🛠️ 3. 技术栈建议 (Tech Stack)

| 模块 | 推荐工具 | 说明 |
| --- | --- | --- |
| **大模型 API** | **DeepSeek-V3** 或 **Qwen2.5-72B** | 逻辑能力强，性价比极高。 |
| **后端框架** | **FastAPI** | 异步处理，适合处理 AI 生成。 |
| **向量检索** | **ChromaDB** | 轻量级，本地存储，适合 MVP 阶段。 |
| **记忆处理** | **LangChain** | 封装了 RAG 和长短期记忆组件。 |
| **前端 UI** | **Next.js + Shadcn/UI** | 快速构建现代化的 Web 聊天界面。 |

---

### 💻 4. 关键代码示例：多角色 RAG 逻辑

```python
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings

class DigitalLifeManager:
    def __init__(self, bot_id):
        self.bot_id = bot_id
        # 为每个角色创建独立的持久化路径
        self.db_path = f"./memory_stores/{bot_id}"
        self.vector_store = Chroma(
            persist_directory=self.db_path, 
            embedding_function=OpenAIEmbeddings()
        )

    def add_memories(self, text_list):
        """支持不断补充 TXT 或 JSON 提取的文本"""
        self.vector_store.add_texts(text_list)
        self.vector_store.persist()

    def get_response(self, user_input, chat_history):
        """获取带有记忆和历史的回答"""
        # 1. 检索该角色的相关记忆
        relevant_docs = self.vector_store.similarity_search(user_input, k=3)
        context = "\n".join([doc.page_content for doc in relevant_docs])
        
        # 2. 构建 System Prompt
        system_prompt = f"""
        你现在是【{self.bot_id}】的数字生命。
        参考记忆：{context}
        历史对话：{chat_history}
        请根据以上信息，模仿【{self.bot_id}】的语气和记忆回答。
        """
        # 3. 调用 LLM 生成回复
        return llm.invoke(system_prompt + user_input)

```

---

### 🚀 5. 开发路线图 (MVP 2.0 阶段)

* **第一周：基础架构搭建**
* 完成 FastAPI 后端和前端界面的基础脚手架。
* 实现 SQLite 存储简单的用户信息和聊天历史。


* **第二周：文件解析与向量化**
* 编写 JSON 提取器（针对微信导出的格式）。
* 接入 ChromaDB，实现基于 `bot_id` 的存储逻辑。


* **第三周：多角色与对话优化**
* 实现多角色切换 UI。
* 通过 System Prompt 调试，确保 AI 能够利用上传的 TXT 记忆。


* **第四周：增量更新与测试**
* 测试重复上传文件是否能正确补充记忆。
* 压力测试：确保长对话下历史记录不丢失。



---

### ⚠️ 注意事项

* **本地化建议：** 如果数据极其私密，建议使用 **Ollama** 在本地运行 `Llama-3` 或 `Qwen` 模型，彻底断开公网连接。
* **数据清洗：** 在上传 JSON 前，前端可以增加一个简单的脱敏提示，或者后端通过正则表达式过滤掉敏感的个人身份信息。

**您想先看哪一部分的具体实现？例如：1. 微信 JSON 解析器的 Python 代码；2. 前端多角色选择的 UI 设计。**