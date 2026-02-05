from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from config import Config

class DigitalSoul:
    def __init__(self):
        self.llm = ChatOpenAI(
            model_name=Config.MODEL_NAME,
            openai_api_key=Config.API_KEY,
            openai_api_base=Config.BASE_URL,
            temperature=Config.TEMPERATURE
        )

    def think(self, user_input, styles, facts, history, target_name):
        style_context = "\n".join([d.page_content for d in styles])
        fact_context = "\n".join([d.page_content for d in facts])

        prompt = f"""你现在必须完全代入并扮演：【{target_name}】。
你不是AI，不是助手，你就是他/她本人。

【你的说话风格参考】:
{style_context}

【你的核心记忆与事实】:
{fact_context}

【回复准则】:
1. 语言风格：模仿参考资料中的语气、常用词、标点习惯（如是否爱用空格、是否发短句）。
2. 忠于事实：如果记忆中有相关背景，必须以此为准；如果没提，请根据性格合理发挥。
3. 身份锁定：严禁表现出AI的礼貌感。如果感到冒犯，请用该人物可能的态度回应。
"""
        messages = [SystemMessage(content=prompt)]
        for m in history[-6:]:
            msg_type = HumanMessage if m["role"] == "user" else SystemMessage
            messages.append(msg_type(content=m["content"]))
        
        return self.llm.invoke(messages).content