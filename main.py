from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv
from openai import OpenAI

# 导入自定义模块
from database import get_db, Bot, ChatHistory
from vector_store import add_memories, query_memories
from utils import parse_txt, parse_wechat_json

load_dotenv()

app = FastAPI(title="Project Echo API")

# 初始化 OpenAI 客户端 (用于生成回复)
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)

# --- Pydantic Schemas ---
class BotCreate(BaseModel):
    id: str
    name: str

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str
    history: List[dict]

# --- API Routes ---

@app.post("/bots/")
def create_bot(bot: BotCreate, db: Session = Depends(get_db)):
    """创建一个新的数字生命"""
    db_bot = db.query(Bot).filter(Bot.id == bot.id).first()
    if db_bot:
        raise HTTPException(status_code=400, detail="Bot ID already exists")
    new_bot = Bot(id=bot.id, name=bot.name)
    db.add(new_bot)
    db.commit()
    return {"status": "success", "bot_id": bot.id}

@app.post("/bots/{bot_id}/upload")
async def upload_memory(
    bot_id: str, 
    file: UploadFile = File(...), 
    target_sender_id: Optional[str] = Form(None), # 仅针对 JSON 有效
    db: Session = Depends(get_db)
):
    """上传 TXT (记忆) 或 JSON (聊天记录)"""
    # 验证 Bot 存在
    if not db.query(Bot).filter(Bot.id == bot_id).first():
        raise HTTPException(status_code=404, detail="Bot not found")

    content_bytes = await file.read()
    content = content_bytes.decode("utf-8")
    
    texts = []
    metadatas = []

    if file.filename.endswith(".txt"):
        # 处理 TXT：作为纯记忆
        raw_texts = parse_txt(content)
        texts = raw_texts
        metadatas = [{"type": "memory", "filename": file.filename} for _ in raw_texts]
        
    elif file.filename.endswith(".json"):
        # 处理 JSON：作为语气样本和记忆
        raw_texts = parse_wechat_json(content, target_sender_id)
        texts = raw_texts
        metadatas = [{"type": "style", "filename": file.filename} for _ in raw_texts]
    
    if texts:
        add_memories(bot_id, texts, metadatas)
        return {"status": "success", "added_chunks": len(texts)}
    else:
        return {"status": "warning", "message": "No valid text parsed"}

@app.post("/bots/{bot_id}/chat")
def chat(bot_id: str, request: ChatRequest, db: Session = Depends(get_db)):
    """与数字生命对话"""
    bot = db.query(Bot).filter(Bot.id == bot_id).first()
    if not bot:
        raise HTTPException(status_code=404, detail="Bot not found")

    user_msg = request.message

    # 1. 检索 RAG 记忆
    relevant_memories = query_memories(bot_id, user_msg, n_results=5)
    memory_context = "\n".join(relevant_memories)

    # 2. 获取最近 10 条历史记录 (短期记忆)
    recent_history = db.query(ChatHistory).filter(ChatHistory.bot_id == bot_id)\
        .order_by(ChatHistory.timestamp.desc()).limit(10).all()
    # 倒序回来
    recent_history = recent_history[::-1]
    
    history_context = ""
    for h in recent_history:
        role_name = "User" if h.role == "user" else bot.name
        history_context += f"{role_name}: {h.content}\n"

    # 3. 构建 System Prompt
    system_prompt = f"""
    你现在是【{bot.name}】。
    
    ### 你的记忆片段 (RAG Context):
    {memory_context}
    
    ### 任务:
    请模仿【{bot.name}】的语气和说话风格，基于上述记忆回复用户。
    如果记忆中包含【语气样本】，请着重模仿其句式、口癖和用词习惯。
    不要直接复述记忆内容，而是将其内化为自己的经历。
    """

    # 4. 调用 LLM
    try:
        messages = [
            {"role": "system", "content": system_prompt},
            # 也可以把历史记录作为 messages 传入，这里简化为拼接到 prompt 或只传最后几句
            {"role": "user", "content": f"历史对话:\n{history_context}\n\n用户现在说: {user_msg}"}
        ]
        
        completion = client.chat.completions.create(
            model=os.getenv("LLM_MODEL", "deepseek-chat"),
            messages=messages,
            temperature=0.7 # 稍微高一点以增加“人味”
        )
        reply = completion.choices[0].message.content
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # 5. 保存历史记录
    user_history = ChatHistory(bot_id=bot_id, role="user", content=user_msg)
    ai_history = ChatHistory(bot_id=bot_id, role="assistant", content=reply)
    db.add(user_history)
    db.add(ai_history)
    db.commit()

    return {"reply": reply}

@app.get("/bots/{bot_id}/history")
def get_history(bot_id: str, db: Session = Depends(get_db)):
    """获取所有历史记录"""
    history = db.query(ChatHistory).filter(ChatHistory.bot_id == bot_id).order_by(ChatHistory.timestamp.asc()).all()
    return history

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)