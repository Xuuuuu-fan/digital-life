import chromadb
from chromadb.utils import embedding_functions

# 持久化存储路径
CHROMA_DATA_PATH = "./chroma_db"

# 使用 ChromaDB 默认的 Sentence Transformer (all-MiniLM-L6-v2)
# 这样你不需要配置 Embedding API Key 也能跑，且完全免费
default_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path=CHROMA_DATA_PATH)

def get_collection(bot_id: str):
    """为每个数字生命创建一个独立的 Collection"""
    return client.get_or_create_collection(
        name=f"bot_{bot_id}",
        embedding_function=default_ef
    )

def add_memories(bot_id: str, texts: list, metadatas: list = None):
    collection = get_collection(bot_id)
    ids = [f"{bot_id}_{i}_{hash(text)}" for i, text in enumerate(texts)]
    
    # 如果没有 metadata，填充默认空值
    if not metadatas:
        metadatas = [{"source": "upload"} for _ in texts]
        
    collection.upsert(
        documents=texts,
        metadatas=metadatas,
        ids=ids
    )

def query_memories(bot_id: str, query_text: str, n_results=5):
    collection = get_collection(bot_id)
    results = collection.query(
        query_texts=[query_text],
        n_results=n_results
    )
    # 展平结果
    if results['documents']:
        return results['documents'][0]
    return []