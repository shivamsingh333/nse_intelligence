import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent.langchain_agent import NseAgent
from rag.indexer import RagIndexer

st.set_page_config(page_title="NSE Live Stock Intelligence", layout="wide")

if "agent" not in st.session_state:
    st.session_state.agent = NseAgent()
if "rag" not in st.session_state:
    st.session_state.rag = RagIndexer()
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

st.title("📊 NSE Live Stock Intelligence System")
st.caption("Privacy-First Local AI Engine Powered by LangChain, LlamaIndex, MCP, and Ollama")

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("💬 AI Market Intelligence Workspace")
    
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            
    if query := st.chat_input("Ask about a stock (e.g., 'What is happening with TCS today?')"):
        with st.chat_message("user"):
            st.markdown(query)
        st.session_state.chat_history.append({"role": "user", "content": query})
        
        target_symbol = None
        for word in query.upper().replace("?", "").split():
            if word in ["RELIANCE", "TCS", "INFY", "HDFCBANK"]:
                target_symbol = word
                break
                
        with st.chat_message("assistant"):
            with st.spinner("Processing local AI reasoning execution chains..."):
                output = st.session_state.agent.process_query(query, symbol_extracted=target_symbol)
                st.markdown(output)
        st.session_state.chat_history.append({"role": "assistant", "content": output})

with col2:
    st.subheader("⚙️ Control Panel & Feed Monitor")
    if st.button("🔄 Trigger Live RSS Sync to Vector DB"):
        with st.spinner("Running embedding computations..."):
            st.session_state.rag.index_all_feeds()
            st.success("Database compilation complete!")
            
    st.markdown("---")
    st.markdown("💡 **Supported Demo Symbols:**\n`RELIANCE`, `TCS`, `INFY`, `HDFCBANK`")