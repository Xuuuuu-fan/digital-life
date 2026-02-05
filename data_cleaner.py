import json
import re

def clean_text(text):
    # 去除微信表情代码 [xxx]、链接、系统提示
    text = re.sub(r'\[.*?\]', '', text)
    text = re.sub(r'http\S+', '', text)
    return text.strip()

def build_training_set(json_data, target_sender_id):
    dataset = []
    messages = json_data if isinstance(json_data, list) else json_data.get('messages', [])
    
    for i in range(len(messages)):
        msg = messages[i]
        # 如果当前这条是“目标人物”说的，且上一条是“别人”说的
        if str(msg.get('senderId')) == str(target_sender_id) and i > 0:
            user_msg = messages[i-1]
            if str(user_msg.get('senderId')) != str(target_sender_id):
                
                input_text = clean_text(user_msg.get('content', ''))
                output_text = clean_text(msg.get('content', ''))
                
                if input_text and output_text:
                    dataset.append({
                        "instruction": "请作为该人物回复以下对话",
                        "input": input_text,
                        "output": output_text
                    })
    
    with open("train_data.json", "w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)
    print(f"清洗完成，生成 {len(dataset)} 条有效样本。")

# 使用方法：
# raw_data = json.load(open("wechat_dump.json"))
# build_training_set(raw_data, "target_user_001")