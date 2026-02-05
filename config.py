import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    API_KEY = os.getenv("DEEPSEEK_API_KEY") or os.getenv("OPENAI_API_KEY")
    BASE_URL = os.getenv("BASE_URL") or "https://api.deepseek.com"
    DB_PATH = "./chroma_db_pro"
    # 嵌入模型：建议使用 shibing624/text2vec-base-chinese 以获得最佳中文精度
    EMBEDDING_MODEL = "shibing624/text2vec-base-chinese"
    MODEL_NAME = "deepseek-chat"
    TEMPERATURE = 0.8 # 较高的随机性有助于还原人类谈吐的灵活性