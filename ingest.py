import os
import json
import shutil
from dotenv import load_dotenv

# 1. 修改 text_splitters (注意加 s)
from langchain_text_splitters import RecursiveCharacterTextSplitter

# 2. 修改 Document 的位置 (核心变更点)
from langchain_core.documents import Document

# 3. 修改其他社区组件位置
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_community.embeddings import HuggingFaceEmbeddings 
from langchain_community.vectorstores import Chroma

load_dotenv()

DATA_PATH = "./memory_data"
DB_PATH = "./chroma_db"

def create_vector_db():
    if not os.path.exists(DATA_PATH):
        os.makedirs(DATA_PATH)
        print("请在 memory_data 文件夹中放入文件。")
        return

    # 1. 加载 TXT 文件
    print("⏳ 正在加载 TXT 记忆...")
    
    txt_loader = DirectoryLoader(
    DATA_PATH, 
    glob="*.txt", 
    loader_cls=TextLoader, 
    loader_kwargs={'encoding': 'utf-8'}
    )
    txt_docs = txt_loader.load()

    # 2. 加载并解析微信 JSON 文件
    print("⏳ 正在加载微信 JSON 记录...")
    json_docs = []
    for file in os.listdir(DATA_PATH):
        if file.endswith(".json"):
            file_path = os.path.join(DATA_PATH, file)
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # 将 JSON 转换为 LangChain 的 Document 格式
                for msg in data:
                    content = f"{msg.get('sender', '未知')}: {msg.get('content', '')}"
                    json_docs.append(Document(page_content=content, metadata={"source": file}))

    all_docs = txt_docs + json_docs
    
    if not all_docs:
        print("❌ 未发现任何记忆数据。")
        return

    # 3. 切片
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=50)
    chunks = text_splitter.split_documents(all_docs)

    # 4. 使用 HuggingFace 本地 Embedding (对中文友好的模型)
    # 这样你就不需要 OpenAI 的 API Key 来做向量化了，完全免费
    print("💾 正在生成向量索引 (使用本地模型 bge-small-zh-v1.5)...")
    embeddings = HuggingFaceEmbeddings(model_name="shibing624/text2vec-base-chinese")

    if os.path.exists(DB_PATH):
        shutil.rmtree(DB_PATH)

    Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=DB_PATH
    )
    print("🎉 微信记忆与文档记忆已融合植入！")

if __name__ == "__main__":
    create_vector_db()
