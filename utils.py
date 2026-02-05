import json
import logging

logger = logging.getLogger(__name__)

def parse_txt(content: str):
    """简单的按段落分割 TXT"""
    # 也可以按固定字符数 (chunk_size=500) 分割
    paragraphs = [p.strip() for p in content.split('\n') if p.strip()]
    return paragraphs

def parse_wechat_json(content: str, target_sender_id: str = None):
    """
    解析微信导出的 JSON。
    假设格式为 List[Dict] 或类似结构，需要根据实际导出的 JSON 结构调整。
    这里演示一种通用逻辑：提取"目标人物"说的话作为语料。
    """
    try:
        data = json.loads(content)
        # 兼容不同的导出格式，这里假设 data 是一个列表
        if not isinstance(data, list):
            # 有些导出工具外层有个 key
            data = data.get('messages', []) or []

        extracted_texts = []
        
        for msg in data:
            # 简单过滤：只保留文本
            msg_type = msg.get('type', '') or msg.get('msgType', '')
            sender = msg.get('sender', '') or msg.get('senderId', '')
            text = msg.get('content', '') or msg.get('message', '')

            # 如果指定了 target_sender_id，只学习这个人的语气
            # 如果没指定，就全部存入（不推荐，会精神分裂）
            if target_sender_id and sender != target_sender_id:
                continue
                
            if text and (str(msg_type) == '1' or msg_type == 'text'):
                # 格式化存储，带上一些元数据标记这是“语气样本”
                extracted_texts.append(f"【语气样本】: {text}")

        return extracted_texts
    except Exception as e:
        logger.error(f"JSON Parsing failed: {e}")
        return []