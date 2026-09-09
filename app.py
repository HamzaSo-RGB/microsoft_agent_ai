import re
import sqlite3
import streamlit as st
from foundry_local_sdk import Configuration, FoundryLocalManager

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="SiteSaha AI | Field Command Center",
    page_icon="🚧",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- MODERN ULTRA-PREMIUM CONSTRUCTION THEME (ADVANCED CSS) ---
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800;900&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: linear-gradient(rgba(10, 12, 16, 0.88), rgba(10, 12, 16, 0.94)),
                    url("https://images.unsplash.com/photo-1541888946425-d0fbb186a5b7?q=80&w=1920") no-repeat center center fixed;
        background-size: cover;
        color: #F0F2F5;
    }

    section[data-testid="stSidebar"] {
        background-color: rgba(18, 20, 26, 0.88) !important;
        backdrop-filter: blur(12px);
        border-right: 1px solid rgba(255, 179, 0, 0.2);
    }

    .hero-banner {
        background: linear-gradient(135deg, rgba(255, 179, 0, 0.95) 0%, rgba(216, 67, 21, 0.95) 100%);
        padding: 28px;
        border-radius: 16px;
        color: #0D0E11;
        text-align: left;
        margin-bottom: 25px;
        box-shadow: 0 10px 30px rgba(255, 179, 0, 0.25);
        border: 1px solid rgba(255, 255, 255, 0.2);
    }
    .hero-banner h1 {
        color: #000000 !important;
        font-weight: 900;
        margin: 0;
        font-size: 2.5rem;
        letter-spacing: -0.5px;
        text-transform: uppercase;
    }
    .hero-banner p {
        color: #111111 !important;
        font-weight: 600;
        margin-top: 6px;
        font-size: 1.05rem;
        opacity: 0.9;
    }

    .stButton > button {
        background: rgba(24, 27, 36, 0.75) !important;
        color: #FFC107 !important;
        border: 1.5px solid rgba(255, 193, 7, 0.4) !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        font-size: 0.88rem !important;
        width: 100%;
        padding: 12px 8px !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        backdrop-filter: blur(8px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    }
    .stButton > button:hover {
        background: #FFC107 !important;
        color: #0A0C10 !important;
        border-color: #FFC107 !important;
        box-shadow: 0 0 20px rgba(255, 193, 7, 0.6);
        transform: translateY(-3px);
    }

    .stChatMessage {
        background: rgba(20, 24, 33, 0.75) !important;
        border: 1px solid rgba(255, 193, 7, 0.15);
        border-radius: 14px !important;
        backdrop-filter: blur(10px);
        margin-bottom: 12px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
    }

    .status-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 14px;
        border-radius: 12px;
        margin-bottom: 15px;
    }
    .status-dot {
        height: 10px;
        width: 10px;
        background-color: #00E676;
        border-radius: 50%;
        display: inline-block;
        margin-right: 6px;
        box-shadow: 0 0 10px #00E676;
    }
    </style>
""",
    unsafe_allow_html=True,
)


# --- INITIALIZE SESSION STATE ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "history" not in st.session_state:
    st.session_state.history = []

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("### 🛠️ System Status")
    st.markdown(
        """
        <div class="status-card">
            <span class="status-dot"></span><b style="color:#00E676;">OFFLINE ACTIVE</b><br>
            <small style="color:#AAA;">Local Runtime Ready</small>
            <hr style="border-color:rgba(255,255,255,0.1); margin:8px 0;">
            <small><b>Model:</b> Phi-3.5-mini (CPU)</small><br>
            <small><b>Engine:</b> Foundry Local SDK</small>
        </div>
    """,
        unsafe_allow_html=True,
    )

    # QUERY HISTORY SECTION
    st.markdown("### 📜 Query History")

    selected_history_query = None
    if not st.session_state.history:
        st.caption("No queries recorded yet.")
    else:
        for idx, q in enumerate(reversed(st.session_state.history)):
            short_q = q if len(q) <= 28 else q[:25] + "..."
            if st.button(f"🔍 {short_q}", key=f"hist_{idx}"):
                selected_history_query = q

    if st.session_state.history:
        if st.button("🗑️ Clear History", key="clear_hist"):
            st.session_state.history = []
            st.session_state.messages = []
            st.rerun()

    st.caption("v2.6 Pro — Field Command Edition")

# --- MAIN HERO HEADER ---
st.markdown(
    """
    <div class="hero-banner">
        <h1>🚧 SITESAHA AI</h1>
        <p>Offline Construction Operations, Tendering, Progress Payments & HSE Command Assistant</p>
    </div>
""",
    unsafe_allow_html=True,
)


# --- 1. MODEL AND DATABASE LOADING ---
@st.cache_resource
def load_llm_model():
    config = Configuration(app_name="MicrosoftApp")

    # Singleton Kontrolü: Zaten initialize edildiyse tekrar etme
    try:
        FoundryLocalManager.initialize(config)
    except Exception:
        pass

    manager = FoundryLocalManager.instance

    model_id = "Phi-3.5-mini-instruct-generic-cpu:2"
    target_model = next(
        (m for m in manager.catalog.list_models() if m.id == model_id), None
    )

    if not target_model:
        return None, "❌ Model not found!"

    if not target_model.is_loaded:
        target_model.load()

    client = target_model.get_chat_client()
    return client, None


def get_db_chunks():
    chunks = []
    try:
        conn = sqlite3.connect("rag_database.db")
        cursor = conn.cursor()
        cursor.execute("SELECT content FROM document_chunks")
        rows = cursor.fetchall()
        conn.close()
        chunks = [row[0] for row in rows if row[0]]
    except Exception as e:
        st.error(f"Database read error: {e}")
    return chunks


def find_best_match(query, chunks):
    if not chunks:
        return None

    query_words = set(re.findall(r"\w+", query.lower()))
    ignore = {
        "what",
        "is",
        "how",
        "to",
        "and",
        "or",
        "the",
        "a",
        "an",
        "for",
        "nedir",
        "ne",
        "nasıl",
        "bir",
        "ve",
        "ile",
    }
    keywords = query_words - ignore

    if not keywords:
        keywords = query_words

    best_score = 0
    best_chunk = None

    for chunk in chunks:
        chunk_lower = chunk.lower()
        matches = sum(1 for kw in keywords if kw in chunk_lower)
        if matches > best_score:
            best_score = matches
            best_chunk = chunk

    if not best_chunk and chunks:
        best_chunk = chunks[0]

    return best_chunk


client, error_msg = load_llm_model()

if error_msg:
    st.error(error_msg)
    st.stop()


# Quick Action Panel (8 Buttons)
st.markdown("#### ⚡ Quick Field & Tender Queries")
row1_col1, row1_col2, row1_col3, row1_col4 = st.columns(4)
row2_col1, row2_col2, row2_col3, row2_col4 = st.columns(4)

selected_button_query = None

with row1_col1:
    if st.button("🚜 Progress Payments", key="q1"):
        selected_button_query = (
            "Hakediş nasıl hesaplanır ve kesintiler nelerdir?"
        )
with row1_col2:
    if st.button("📊 170 / 350 Accounts", key="q2"):
        selected_button_query = "170 ve 350 hesaplar nasıl kullanılır?"
with row1_col3:
    if st.button("📑 VAT Withholding Rate", key="q3"):
        selected_button_query = (
            "Yapım işlerinde KDV tevkifat oranı kaçtır ve nasıl uygulanır?"
        )
with row1_col4:
    if st.button("🏛️ Letters of Guarantee", key="q4"):
        selected_button_query = (
            "Geçici ve kesin teminat mektubu oranları nelerdir?"
        )

with row2_col1:
    if st.button("🛟 Work at Height HSE", key="q5"):
        selected_button_query = "Yüksekte çalışma emniyet kuralları nelerdir?"
with row2_col2:
    if st.button("🏗️ Concrete Pouring & Curing", key="q6"):
        selected_button_query = (
            "Sıcak ve soğuk havalarda beton dökümü ve kürleme nasıl yapılır?"
        )
with row2_col3:
    if st.button("⛏️ Excavation & Shoring", key="q7"):
        selected_button_query = (
            "Derin kazı ve hendeklerde güvenlik ve iksa kuralları nelerdir?"
        )
with row2_col4:
    if st.button("🥾 Site PPE Standards", key="q8"):
        selected_button_query = "Şantiyede kullanılması zorunlu kişisel koruyucu donanımlar nelerdir?"

st.markdown("<br>", unsafe_allow_html=True)

# RENDER CHAT HISTORY
for message in st.session_state.messages:
    avatar = "👷‍♂️" if message["role"] == "user" else "🤖"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

user_query = st.chat_input(
    "Enter your field, regulatory, tender, or payment question..."
)

# Determine Active Query
active_query = selected_button_query or selected_history_query or user_query

if active_query:
    if active_query not in st.session_state.history:
        st.session_state.history.append(active_query)

    st.session_state.messages.append({"role": "user", "content": active_query})
    with st.chat_message("user", avatar="👷‍♂️"):
        st.markdown(active_query)

    chunks = get_db_chunks()
    matched_chunk = find_best_match(active_query, chunks)

    with st.chat_message("assistant", avatar="🤖"):
        if not chunks:
            answer = "⚠️ Field database not found. Please run `python ingest.py` first."
        else:
            prompt = f"""You are an expert Field AI Assistant supporting site engineers and contractors.
Answer the question clearly, concisely, and in bullet points.

CRITICAL LANGUAGE RULE: 
- If the user's query is in Turkish, reply in Turkish.
- If the user's query is in English, reply in English.

DOCUMENT:
{matched_chunk}

USER QUESTION:
{active_query}
"""
            with st.spinner("Scanning site records..."):
                try:
                    response = client.complete_chat(
                        messages=[{"role": "user", "content": prompt}]
                    )
                    answer = response.choices[0].message.content
                except Exception as e:
                    if "cancelled" in str(e).lower():
                        answer = "⚠️ İşlem zaman aşımına uğradı. Lütfen soruyu tekrar göndermek için butona yeniden basın."
                    else:
                        answer = f"⚠️ Error occurred: {e}"

        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})