import streamlit as st
import re
from rag import ask

#==================================================
# PAGE CONFIG
#==================================================

st.set_page_config(
    page_title="GitLab Handbook Assistant",
    page_icon="🦊",
    layout="wide",
    initial_sidebar_state="expanded",
)

#==================================================
# CSS
#==================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;500;600&display=swap');

:root {
    --gl-orange:  #FC6D26;
    --gl-purple:  #6B4FBB;
    --gl-dark:    #1a1a2e;
    --gl-darker:  #0d0d1a;
    --gl-card:    #13132a;
    --gl-border:  #252540;
    --gl-border2: #1e1e38;
    --text-main:  #e2e2f0;
    --text-muted: #7070a0;
    --text-dim:   #404060;
}

#MainMenu,
footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: transparent;
}
.stDeployButton { display: none; }
.block-container { padding-top: 1.5rem !important; max-width: 900px; }

.stApp {
    background: var(--gl-darker);
    font-family: 'IBM Plex Sans', sans-serif;
}

[data-testid="stSidebar"] {
    background: var(--gl-dark) !important;
    border-right: 1px solid var(--gl-border);
}
[data-testid="stSidebar"] * { color: var(--text-main) !important; }

.app-header {
    position: fixed;
    top: 0;
    left: 21rem; /* adjust for sidebar width */
    right: 0;

    z-index: 999;

    background: var(--gl-darker);

    padding: 16px 24px;

    border-bottom: 1px solid var(--gl-border);

    display: flex;
    align-items: flex-end;
    gap: 16px;
}
.block-container {
    padding-top: 90px !important;
    max-width: 900px;
}
.app-logo {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 1.5rem;
    font-weight: 600;
    color: var(--gl-orange);
    letter-spacing: -0.5px;
    line-height: 1;
}
.app-tagline {
    font-size: 0.8rem;
    color: var(--text-muted);
    font-weight: 300;
    padding-bottom: 2px;
}

.welcome-card {
    background: linear-gradient(135deg, #131328, #181832);
    border: 1px solid var(--gl-border);
    border-top: 2px solid var(--gl-orange);
    border-radius: 10px;
    padding: 20px 24px;
    margin-bottom: 1.4rem;
}
.welcome-card h4 {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.85rem;
    color: var(--gl-orange);
    margin: 0 0 10px 0;
}
.welcome-card ul {
    color: var(--text-muted);
    font-size: 0.85rem;
    line-height: 2;
    margin: 0;
    padding-left: 1.2rem;
}

.msg-wrap { margin: 12px 0; }

.msg-user {
    background: linear-gradient(135deg, #1c1c38, #222244);
    border: 1px solid var(--gl-border);
    border-radius: 10px 10px 3px 10px;
    padding: 12px 16px;
    margin-left: 8%;
    color: var(--text-main);
    font-size: 0.92rem;
    line-height: 1.6;
}

.msg-bot {
    background: linear-gradient(135deg, #0f0f22, #131328);
    border: 1px solid var(--gl-border2);
    border-left: 3px solid var(--gl-orange);
    border-radius: 3px 10px 10px 10px;
    padding: 14px 18px;
    margin-right: 5%;
    color: var(--text-main);
    font-size: 0.92rem;
    line-height: 1.7;
}
.msg-bot p  { margin: 0.3rem 0; }
.msg-bot ul { padding-left: 1.4rem; margin: 0.4rem 0; }
.msg-bot li { margin: 0.25rem 0; }
.msg-bot strong { color: #c8c8e8; }

.msg-bot.blocked {
    border-left-color: #aa4444;
    background: linear-gradient(135deg, #1a0f0f, #1e1212);
}
.msg-bot.no-results {
    border-left-color: var(--text-dim);
    background: linear-gradient(135deg, #111120, #141425);
}

.msg-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-bottom: 8px;
}
.msg-label.user { color: var(--gl-purple); }
.msg-label.bot  { color: var(--gl-orange); }
.msg-label.warn { color: #aa4444; }
.msg-label.info { color: var(--text-dim); }

.sources-block {
    margin-top: 12px;
    padding-top: 10px;
    border-top: 1px solid var(--gl-border);
}
.sources-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.62rem;
    color: var(--text-dim);
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-bottom: 6px;
}
.source-pill {
    display: inline-block;
    background: #0f1a0f;
    border: 1px solid #1e3a1e;
    border-radius: 3px;
    padding: 3px 9px;
    font-size: 0.7rem;
    color: #5aaa5a;
    margin: 2px 3px 2px 0;
    text-decoration: none;
    font-family: 'IBM Plex Mono', monospace;
    transition: all 0.15s;
    word-break: break-all;
}
.source-pill:hover {
    border-color: var(--gl-orange);
    color: var(--gl-orange);
    background: #1a0f05;
}

.guard-badge {
    display: inline-block;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.6rem;
    padding: 2px 7px;
    border-radius: 3px;
    margin: 8px 4px 0 0;
    letter-spacing: 0.5px;
}
.guard-ok   { background: #0f200f; color: #5aaa5a; border: 1px solid #1e3a1e; }
.guard-warn { background: #20100f; color: #aa5a5a; border: 1px solid #3a1e1e; }
.guard-info { background: #101020; color: #5a5aaa; border: 1px solid #1e1e3a; }

.stTextInput input {
    background: var(--gl-card) !important;
    border: 1px solid var(--gl-border) !important;
    border-radius: 8px !important;
    color: var(--text-main) !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
    font-size: 0.92rem !important;
}
.stTextInput input:focus {
    border-color: var(--gl-orange) !important;
    box-shadow: 0 0 0 2px rgba(252,109,38,0.12) !important;
}
.stTextInput input::placeholder { color: var(--text-dim) !important; }

.stButton > button {
    background: var(--gl-orange) !important;
    color: white !important;
    border: none !important;
    border-radius: 7px !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.78rem !important;
    font-weight: 600 !important;
    transition: opacity 0.15s !important;
}
.stButton > button:hover { opacity: 0.82 !important; }

::-webkit-scrollbar { width: 3px; }
::-webkit-scrollbar-track { background: var(--gl-darker); }
::-webkit-scrollbar-thumb { background: var(--gl-border); border-radius: 2px; }
</style>
""", unsafe_allow_html=True)


#==================================================
# SESSION STATE
#==================================================

if "messages"    not in st.session_state: st.session_state.messages    = []
if "input_key"   not in st.session_state: st.session_state.input_key   = 0



#==================================================
# MARKDOWN → HTML CONVERTER
#==================================================


def render_message(msg: dict):

    role = msg["role"]

    # ---------------- USER ----------------
    if role == "user":

        st.markdown(
            f"""
<div class="msg-wrap">
    <div class="msg-user">
        <div class="msg-label user">you</div>
        {msg["content"]}
    </div>
</div>
""",
            unsafe_allow_html=True,
        )

        return

    # ---------------- ASSISTANT ----------------

    status = msg.get("status", "ok")

    if status == "blocked":
        st.warning(msg["content"])
        return

    if status == "no_results":
        st.info(msg["content"])
        return

    # assistant label
    st.markdown(
        """
<div class="msg-label bot">
gitbot
</div>
""",
        unsafe_allow_html=True,
    )


    st.markdown(msg["content"])

    #sources
    sources = msg.get("sources", [])

    if sources:

        st.markdown("##### 📎 Sources")

        for source in sources:

            st.markdown(
                f"- [{source['title']}]({source['url']})"
            )            
                
                
def handle_query(question: str):
    st.session_state.messages.append({"role": "user", "content": question})
    st.session_state.input_key += 1

    with st.spinner("Searching the database..."):
        result = ask(question)



    st.session_state.messages.append({
        "role":       "assistant",
        "content":    result["answer"],
        "sources":    result["sources"],
        "guardrails": result["guardrails"],
        "status":     result["status"],
    })
    st.rerun()


#==================================================
#SIDEBAR
#==================================================

with st.sidebar:
    st.markdown("### 🦊 GitBot")
    st.markdown("---")

    st.markdown("**Data sources**")
    st.markdown("- 📘 GitLab Handbook")
    st.markdown("- 🚀 GitLab Releases & What's New")
    st.markdown("---")

    if st.button("🗑 Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")

    st.markdown(
        "<p style='font-size:0.68rem;color:#404060;'>RAG · BGE · AstraDB · Gemini</p>",
        unsafe_allow_html=True
    )

#==================================================
#HEADER
#==================================================

st.markdown("""
<div class="app-header">
    <div class="app-logo">&#x1F98A; GitBot</div>
    <div class="app-tagline">Ask anything about GitLab's Handbook, culture, and processes</div>
</div>
""", unsafe_allow_html=True)


#==================================================
# WELCOME + SUGGESTIONS
#==================================================

SUGGESTIONS = [
    "What is GitLab's approach to remote work?",
    "How does GitLab handle code reviews?",
    "What are GitLab's core values?",
    "How does GitLab approach hiring?",
    "What is GitLab's release process?",
    "How does GitLab handle performance reviews?",
]

if not st.session_state.messages:
    st.markdown("""
<div class="welcome-card">
    <h4>&#x1F44B; What can I help you with?</h4>
    <ul>
        <li>Engineering processes, code review, and CI/CD</li>
        <li>GitLab culture, values, and remote work policies</li>
        <li>Hiring, onboarding, and career development</li>
        <li>Product direction and recent releases</li>
    </ul>
</div>
""", unsafe_allow_html=True)

    cols = st.columns(2)
    for i, s in enumerate(SUGGESTIONS):
        if cols[i % 2].button(s, key=f"sug_{i}", use_container_width=True):
            handle_query(s)


#==================================================
# CHAT HISTORY
#==================================================

for msg in st.session_state.messages:
    render_message(msg)


#==================================================
# INPUT
#==================================================

st.markdown("<br>", unsafe_allow_html=True)

with st.form(key=f"form_{st.session_state.input_key}", border=False):
    col_input, col_btn = st.columns([5, 1])

    with col_input:
        user_input = st.text_input(
            "question",
            placeholder="Ask about GitLab's handbook, processes, culture...",
            label_visibility="collapsed",
            key=f"q_{st.session_state.input_key}",
        )

    with col_btn:
        send = st.form_submit_button(
            "Send →",
            use_container_width=True
        )

if send and user_input.strip():
    handle_query(user_input.strip())