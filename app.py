import streamlit as st
import time
from database import MemoryBank
from brain import DigitalSoul
import processor

# 页面配置
st.set_page_config(page_title="数字生命 2.0 Pro", layout="wide")

# 初始化
if "bank" not in st.session_state: 
    try:
        st.session_state.bank = MemoryBank()
    except Exception as e:
        st.error(f"模型初始化失败，可能是正在下载模型，请稍等或检查网络。具体错误: {e}")

if "soul" not in st.session_state: st.session_state.soul = DigitalSoul()
if "target_name" not in st.session_state: st.session_state.target_name = "未识别"

# 侧边栏
with st.sidebar:
    st.header("🧬 记忆载入中心")
    json_file = st.file_uploader("1. 聊天记录 (JSON)", type=['json'])
    txt_file = st.file_uploader("2. 个人记忆 (TXT)", type=['txt'])
    
    if st.button("🚀 启动深度学习", use_container_width=True):
        if not json_file and not txt_file:
            st.warning("请至少上传一个文件！")
        else:
            # 使用 status 组件显示实时进度
            with st.status("🛸 正在进行灵魂融合...", expanded=True) as status:
                all_docs = []
                
                if json_file:
                    st.write("正在解析聊天记录，学习说话语气...")
                    style_docs, name = processor.process_dynamic_json(json_file)
                    st.session_state.target_name = name
                    all_docs.extend(style_docs)
                    st.write(f"✅ 成功识别目标人物: {name}")

                if txt_file:
                    st.write("正在提取背景事实记忆...")
                    fact_docs = processor.process_memory_txt(txt_file, st.session_state.target_name)
                    all_docs.extend(fact_docs)

                if all_docs:
                    st.write(f"正在将 {len(all_docs)} 条碎片植入向量大脑 (这一步最慢)...")
                    st.session_state.bank.add_memories(all_docs)
                    status.update(label="✅ 融合成功！", state="complete", expanded=False)
                    st.success("学习完成，现在可以开始对话了。")
                    time.sleep(1)
                    st.rerun()

    if st.button("🗑️ 清空灵魂缓存"):
        st.session_state.bank.clear()
        st.rerun()

# 主界面
st.title(f"🧬 与 {st.session_state.target_name} 对话中")

if "messages" not in st.session_state: st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]): st.markdown(m["content"])

if prompt := st.chat_input("说点什么..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"): st.markdown(prompt)

    with st.chat_message("assistant"):
        # 检索并思考
        with st.spinner("回想中..."):
            styles, facts = st.session_state.bank.search_context(prompt)
            response = st.session_state.soul.think(
                prompt, styles, facts, st.session_state.messages, st.session_state.target_name
            )
            st.markdown(response)
            
        with st.expander("🛠️ 后台逻辑检查"):
            st.write("语气匹配：", [d.page_content for d in styles])
            st.write("事实匹配：", [d.page_content for d in facts])

    st.session_state.messages.append({"role": "assistant", "content": response})