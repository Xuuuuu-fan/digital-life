import streamlit as st
import requests
import json

# 后端 API 地址
API_BASE_URL = "http://localhost:8000"

st.set_page_config(page_title="Project Echo - 数字生命", page_icon="🧬", layout="wide")

st.title("🧬 Project Echo: 数字生命孵化器")

# --- 侧边栏：管理与设置 ---
with st.sidebar:
    st.header("⚙️ 控制面板")
    
    # 1. 创建新角色
    with st.expander("1. 创建新角色 (Create Bot)", expanded=True):
        new_bot_id = st.text_input("设置 ID (英文, 如 mom)", key="new_id")
        new_bot_name = st.text_input("设置昵称 (如 妈妈)", key="new_name")
        if st.button("✨ 创建角色"):
            if new_bot_id and new_bot_name:
                try:
                    res = requests.post(f"{API_BASE_URL}/bots/", json={"id": new_bot_id, "name": new_bot_name})
                    if res.status_code == 200:
                        st.success(f"角色 {new_bot_name} 创建成功！")
                    else:
                        st.error(f"创建失败: {res.text}")
                except Exception as e:
                    st.error(f"连接错误: {e}")

    st.divider()

    # 2. 选择当前角色
    st.header("2. 选择当前角色")
    # 由于后端 MVP 没写“获取所有列表”接口，这里手动输入 ID 切换
    current_bot_id = st.text_input("输入要对话的角色 ID", value="mom", help="输入上方创建的 ID")
    
    st.divider()

    # 3. 记忆注入
    if current_bot_id:
        with st.expander("3. 注入记忆 (Upload Memory)"):
            st.info(f"正在为【{current_bot_id}】上传数据")
            uploaded_file = st.file_uploader("上传 TXT 日记或 JSON 聊天记录", type=["txt", "json"])
            
            target_sender = ""
            if uploaded_file and uploaded_file.name.endswith(".json"):
                target_sender = st.text_input("JSON 中的目标说话人 ID (Sender ID)", 
                                            help="只学习该 ID 说的话作为语气样本")
            
            if st.button("📤 上传并学习"):
                if uploaded_file:
                    files = {"file": (uploaded_file.name, uploaded_file, "multipart/form-data")}
                    data = {}
                    if target_sender:
                        data["target_sender_id"] = target_sender
                    
                    with st.spinner("正在解析并存入向量库..."):
                        try:
                            res = requests.post(f"{API_BASE_URL}/bots/{current_bot_id}/upload", files=files, data=data)
                            if res.status_code == 200:
                                st.success(f"学习完成！新增 {res.json().get('added_chunks')} 条记忆片段。")
                            else:
                                st.error(f"上传失败: {res.text}")
                        except Exception as e:
                            st.error(f"连接错误: {e}")

# --- 主界面：聊天窗口 ---

if not current_bot_id:
    st.warning("请在左侧侧边栏输入或创建一个角色 ID 以开始。")
    st.stop()

# 初始化 Session State 中的聊天记录
if "messages" not in st.session_state:
    st.session_state.messages = []

# 获取历史记录 (每次刷新页面或发送消息时同步)
def sync_history():
    try:
        res = requests.get(f"{API_BASE_URL}/bots/{current_bot_id}/history")
        if res.status_code == 200:
            history = res.json()
            # 转换格式适配 Streamlit
            st.session_state.messages = []
            for h in history:
                role = "user" if h["role"] == "user" else "assistant"
                st.session_state.messages.append({"role": role, "content": h["content"]})
    except:
        pass

# 页面加载时同步一次历史
sync_history()

# 渲染聊天记录
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# 聊天输入框
if prompt := st.chat_input(f"和 {current_bot_id} 说点什么..."):
    # 1. 显示用户输入
    with st.chat_message("user"):
        st.write(prompt)
    
    # 2. 发送给后端
    try:
        with st.spinner("对方正在思考..."):
            res = requests.post(
                f"{API_BASE_URL}/bots/{current_bot_id}/chat",
                json={"message": prompt}
            )
            
            if res.status_code == 200:
                reply = res.json()["reply"]
                # 3. 显示 AI 回复
                with st.chat_message("assistant"):
                    st.write(reply)
                # 更新本地状态
                st.session_state.messages.append({"role": "user", "content": prompt})
                st.session_state.messages.append({"role": "assistant", "content": reply})
            else:
                st.error(f"API Error: {res.text}")
    except Exception as e:
        st.error(f"Connection Error: {e}")