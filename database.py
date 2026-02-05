from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

DATABASE_URL = "sqlite:///./echo.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Bot(Base):
    __tablename__ = "bots"
    id = Column(String, primary_key=True, index=True) # 自定义 ID，如 "father"
    name = Column(String)
    created_at = Column(DateTime, default=datetime.now)
    # 关联聊天记录
    histories = relationship("ChatHistory", back_populates="bot")

class ChatHistory(Base):
    __tablename__ = "chat_history"
    id = Column(Integer, primary_key=True, index=True)
    bot_id = Column(String, ForeignKey("bots.id"))
    role = Column(String)  # "user" or "assistant"
    content = Column(Text)
    timestamp = Column(DateTime, default=datetime.now)
    
    bot = relationship("Bot", back_populates="histories")

# 初始化数据库表
Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()