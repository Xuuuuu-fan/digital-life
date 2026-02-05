import json
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

def process_dynamic_json(uploaded_file):
    # 读取文件流
    content_bytes = uploaded_file.read()
    raw_data = json.loads(content_bytes.decode("utf-8"))
    
    docs = []
    target_name = "对方" 
    
    # 自动识别姓名：从非本人的消息里找
    for msg in raw_data:
        if not msg.get("isSelf") and msg.get("type") == 1:
            # 优先从字段中取名字，取不到就叫“他”
            target_name = msg.get("senderName") or msg.get("talker") or "目标人物"
            if len(target_name) > 15: # 如果是长微信号 ID，截断一下
                target_name = "对方"
            break

    current_input, current_output = [], []
    last_is_self = None

    for msg in raw_data:
        if msg.get('type') != 1 or not msg.get('content'): continue
        
        content = str(msg['content']).strip()
        is_self = msg.get('isSelf')

        if is_self:
            if last_is_self is False and current_output:
                input_str = " ".join(current_input)
                output_str = " ".join(current_output)
                # 提高精度：过滤掉太短的无意义对话
                if len(input_str) > 1 and len(output_str) > 1:
                    docs.append(Document(
                        page_content=f"对话录 - 用户: {input_str} | {target_name}: {output_str}",
                        metadata={"data_type": "style", "response": output_str}
                    ))
                current_input, current_output = [], []
            current_input.append(content)
        else:
            current_output.append(content)
        last_is_self = is_self
        
    return docs, target_name

def process_memory_txt(uploaded_file, target_name):
    text = uploaded_file.read().decode("utf-8")
    splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=30)
    chunks = splitter.split_text(text)
    return [Document(page_content=f"关于{target_name}的背景事实: {c}", 
                     metadata={"data_type": "fact"}) for c in chunks]