import streamlit as st
import pandas as pd
import requests
import json
import os
from datetime import datetime

# ─────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────

GROQ_API_KEY = "aAPI OF GROQ"  # Replace with your actual Groq API key
GROQ_API_URL = "API OF GROQ"
GROQ_MODEL = "MODEL"  # Fast and free model on Groq
DATA_FILE = "data.csv"

# ─────────────────────────────────────────────
# Page Setup
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="AI Doctor Chatbot",
    page_icon="🏥",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
# CSS Styling — Chat UI
# ─────────────────────────────────────────────

st.markdown("""
<style>
    /* Base */
    .stApp {
        background-color: #f0f4f8;
        font-family: 'Segoe UI', sans-serif;
    }

    /* Header */
    .chat-header {
        background: linear-gradient(135deg, #1a6b3c, #27ae60);
        color: white;
        padding: 18px 24px;
        border-radius: 12px;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        gap: 12px;
        box-shadow: 0 4px 15px rgba(39,174,96,0.3);
    }
    .chat-header h1 { margin: 0; font-size: 1.4rem; font-weight: 700; }
    .chat-header p  { margin: 4px 0 0; font-size: 0.85rem; opacity: 0.9; }

    /* Chat container */
    .chat-container {
        background: white;
        border-radius: 12px;
        padding: 20px;
        min-height: 420px;
        max-height: 520px;
        overflow-y: auto;
        box-shadow: 0 2px 12px rgba(0,0,0,0.08);
        margin-bottom: 16px;
    }

    /* Message bubbles */
    .msg-row-user   { display: flex; justify-content: flex-end; margin-bottom: 12px; }
    .msg-row-bot    { display: flex; justify-content: flex-start; margin-bottom: 12px; }
    .bubble-user {
        background: linear-gradient(135deg, #27ae60, #1e8449);
        color: white;
        padding: 12px 16px;
        border-radius: 18px 18px 4px 18px;
        max-width: 75%;
        font-size: 0.92rem;
        line-height: 1.5;
        box-shadow: 0 2px 8px rgba(39,174,96,0.25);
    }
    .bubble-bot {
        background: #f7f9fc;
        color: #2c3e50;
        padding: 12px 16px;
        border-radius: 18px 18px 18px 4px;
        max-width: 78%;
        font-size: 0.92rem;
        line-height: 1.6;
        border: 1px solid #e8ecf0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    .bubble-bot strong { color: #1a6b3c; }
    .bot-avatar {
        width: 34px; height: 34px;
        background: linear-gradient(135deg, #27ae60, #1e8449);
        border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-size: 16px; margin-right: 8px; flex-shrink: 0;
    }
    .timestamp {
        font-size: 0.7rem;
        color: #aab;
        margin-top: 4px;
        text-align: right;
    }

    /* Severity badges */
    .badge-low    { background:#d5f5e3; color:#1e8449; padding:3px 10px; border-radius:20px; font-size:0.78rem; font-weight:600; }
    .badge-medium { background:#fef9e7; color:#d68910; padding:3px 10px; border-radius:20px; font-size:0.78rem; font-weight:600; }
    .badge-high   { background:#fdecea; color:#c0392b; padding:3px 10px; border-radius:20px; font-size:0.78rem; font-weight:600; }

    /* Input area */
    .input-area {
        background: white;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.08);
    }

    /* Language toggle */
    .lang-pill {
        display: inline-block;
        padding: 4px 14px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        cursor: pointer;
    }

    /* Hide Streamlit default elements */
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding-top: 1rem !important; }

    /* Sidebar */
    .sidebar-info {
        background: #f0faf4;
        border: 1px solid #b7e4c7;
        border-radius: 8px;
        padding: 12px;
        font-size: 0.85rem;
        color: #1a5e2f;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Load Disease Dataset
# ─────────────────────────────────────────────

@st.cache_data
def load_data():
    """Load the disease dataset from CSV."""
    try:
        df = pd.read_csv(DATA_FILE, engine='python', on_bad_lines='skip')
        df.columns = df.columns.str.strip().str.lower()
        return df
    except FileNotFoundError:
        st.error(f"Dataset file '{DATA_FILE}' not found. Make sure it is in the same directory as app.py.")
        return pd.DataFrame()

# ─────────────────────────────────────────────
# Symptom Matching Logic
# ─────────────────────────────────────────────

def match_disease(user_input: str, df: pd.DataFrame) -> dict | None:
    """
    Keyword-based symptom matching.
    Returns the best-matched disease dict or None if no match found.
    """
    if df.empty:
        return None

    user_input_lower = user_input.lower().strip()
    words = user_input_lower.replace(",", " ").split()

    scores = []

    for _, row in df.iterrows():
        symptoms_text = str(row.get("symptoms", "")).lower()
        disease_name  = str(row.get("disease", "")).lower()

        score = 0

        # Score each user word against symptom tokens
        for word in words:
            if len(word) < 3:
                continue
            # Exact token match
            if word in symptoms_text.split():
                score += 3
            # Partial / substring match
            elif word in symptoms_text:
                score += 1
            # Match against disease name itself
            if word in disease_name:
                score += 2

        scores.append(score)

    best_idx = scores.index(max(scores))
    best_score = scores[best_idx]

    if best_score == 0:
        return None  # No meaningful match

    row = df.iloc[best_idx]
    return {
        "disease":     row.get("disease", "Unknown"),
        "description": row.get("description", ""),
        "precautions": row.get("precautions", ""),
        "serious":     row.get("serious", "Medium"),
        "score":       best_score,
    }

# ─────────────────────────────────────────────
# Groq AI Response
# ─────────────────────────────────────────────

def get_ai_response(user_input: str, matched: dict | None, language: str) -> str:
    """
    Call Groq API to generate a friendly conversational doctor response.
    Falls back to a template-based response if the API key is not set.
    """

    # 🔥 STRONG LANGUAGE CONTROL
    lang_note = """
CRITICAL RULE:
You MUST ALWAYS respond ONLY in Roman Urdu (Urdu written in English letters).
Never use English words.
Keep sentences simple, friendly, and easy to understand.
"""

    # Build context (🔧 REDUCED LENGTH → prevents API 400)
    if matched:
        context = (
            f"Disease: {matched['disease']}\n"
            f"Description: {str(matched['description'])[:120]}\n"
            f"Precautions: {str(matched['precautions'])[:120]}\n"
            f"Severity: {matched['serious']}"
        )

        system_prompt = f"""
You are a friendly AI doctor chatbot helping rural users in Pakistan.

Your job:
- Explain health conditions in simple Roman Urdu
- Be calm, caring, and supportive
- Do NOT use medical jargon
- Keep response short

{lang_note}
"""

        user_message = (
            f"Patient: {user_input}\n\n"
            f"Info:\n{context}\n\n"
            "Reply in Roman Urdu only."
        )

    else:
        system_prompt = f"""
You are a friendly AI doctor chatbot for rural Pakistan.

User has symptoms but no exact disease matched.

Your job:
- Give simple advice
- Encourage rest and hydration
- Suggest doctor if needed
- Respond ONLY in Roman Urdu

{lang_note}
"""

        user_message = f"Patient: {user_input}. Give advice in Roman Urdu."

    # Skip API call if key missing
    if GROQ_API_KEY == "YOUR_GROQ_API_KEY_HERE" or not GROQ_API_KEY.strip():
        return _fallback_response(matched, language)

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        "max_tokens": 150,   # 🔧 reduced
        "temperature": 0.3,  # stable output
    }

    try:
        resp = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=15)

        # 🔥 HANDLE ERROR WITHOUT BREAKING APP
        if resp.status_code != 200:
            print("Groq API error:", resp.text)  # debug only
            return _fallback_response(matched, language)

        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()

    except requests.exceptions.Timeout:
        return _fallback_response(matched, language)

    except Exception as e:
        print("Error:", str(e))  # debug only
        return _fallback_response(matched, language)


def _fallback_response(matched: dict | None, language: str) -> str:
    """Template-based fallback"""

    if not matched:
        return (
            "Aap ke symptoms se koi specific bimari identify nahi hui. "
            "Aram karein, pani piyen, aur agar tabiyat theek na ho to doctor se milen."
        )

    d = matched

    sev_map = {
        "Low": "zyada serious nahi",
        "Medium": "thoda serious ho sakta hai",
        "High": "serious ho sakta hai, doctor se zaroor milen"
    }

    severity_ur = sev_map.get(d["serious"], "pata nahi")

    return (
        f"Aap ko {d['disease']} ho sakta hai. "
        f"{str(d['description'])[:80]}... "
        f"Yeh {severity_ur}. "
        f"Ehtiyaat: {str(d['precautions'])[:100]}"
    )

# ─────────────────────────────────────────────
# Session State Initialisation
# ─────────────────────────────────────────────

if "messages" not in st.session_state:
    st.session_state.messages = []

if "language" not in st.session_state:
    st.session_state.language = "English"

# ─────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────

with st.sidebar:
    st.markdown("## Settings")

    lang = st.radio(
        "Response Language",
        options=["English", "Roman Urdu"],
        index=0 if st.session_state.language == "English" else 1,
        horizontal=True,
    )
    st.session_state.language = lang

    st.markdown("---")
    st.markdown("### How to Use")
    st.markdown("""
<div class='sidebar-info'>
<b>Describe your symptoms</b> in plain language, e.g.:<br><br>
• <i>I have fever and body ache</i><br>
• <i>Mujhe bukhar aur sir dard hai</i><br>
• <i>Stomach pain and vomiting</i><br><br>
The bot will identify the likely condition and give advice.
</div>
""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### Supported Diseases")
    df_sidebar = load_data()
    if not df_sidebar.empty:
        for d in df_sidebar["disease"].tolist():
            st.markdown(f"- {d}")

    st.markdown("---")
    if st.button("Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    st.caption("⚠️ This is an AI assistant only. Always consult a qualified doctor for medical decisions.")

# ─────────────────────────────────────────────
# Header
# ─────────────────────────────────────────────

st.markdown("""
<div class="chat-header">
    <div style="font-size:2rem;">🏥</div>
    <div>
        <h1>AI Doctor Chatbot</h1>
        <p>Describe your symptoms — I'll help identify possible conditions</p>
    </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Chat Window
# ─────────────────────────────────────────────

df = load_data()

# Welcome message on first load
if not st.session_state.messages:
    welcome = (
        "Assalam o Alaikum! Main aap ka AI Doctor hoon. Apne symptoms batayein, main madad karunga."
        if st.session_state.language == "Roman Urdu"
        else "Hello! I'm your AI Doctor assistant. Please describe your symptoms and I'll do my best to help you."
    )
    st.session_state.messages.append({"role": "bot", "text": welcome, "time": datetime.now().strftime("%H:%M")})

# Render messages
chat_html = '<div class="chat-container" id="chat-box">'
for msg in st.session_state.messages:
    t = msg.get("time", "")
    if msg["role"] == "user":
        chat_html += f"""
        <div class="msg-row-user">
            <div>
                <div class="bubble-user">{msg['text']}</div>
                <div class="timestamp">{t}</div>
            </div>
        </div>"""
    else:
        chat_html += f"""
        <div class="msg-row-bot">
            <div class="bot-avatar">🩺</div>
            <div>
                <div class="bubble-bot">{msg['text']}</div>
                <div class="timestamp">{t}</div>
            </div>
        </div>"""
chat_html += "</div>"
st.markdown(chat_html, unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Input Area
# ─────────────────────────────────────────────

st.markdown('<div class="input-area">', unsafe_allow_html=True)

with st.form(key="chat_form", clear_on_submit=True):
    col1, col2 = st.columns([6, 1])
    with col1:
        user_input = st.text_input(
            label="symptoms",
            placeholder="Type your symptoms here... (e.g., fever, sir dard, body pain)",
            label_visibility="collapsed",
        )
    with col2:
        submitted = st.form_submit_button("Send", use_container_width=True)

st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Process Input
# ─────────────────────────────────────────────

if submitted and user_input.strip():
    now = datetime.now().strftime("%H:%M")

    # Add user message
    st.session_state.messages.append({"role": "user", "text": user_input.strip(), "time": now})

    # Match disease
    matched = match_disease(user_input, df)

    # Get AI (or fallback) response
    with st.spinner("Analyzing symptoms..."):
        ai_text = get_ai_response(user_input, matched, st.session_state.language)

    # Append severity badge if matched
    if matched:
        sev = matched["serious"]
        badge_class = {"Low": "badge-low", "Medium": "badge-medium", "High": "badge-high"}.get(sev, "badge-medium")
        badge_label = {"Low": "Low Risk", "Medium": "Moderate Risk", "High": "High Risk"}.get(sev, sev)
        severity_html = f' &nbsp;<span class="{badge_class}">{badge_label}</span>'
    else:
        severity_html = ""

    bot_response = f"{ai_text}{severity_html}"
    st.session_state.messages.append({"role": "bot", "text": bot_response, "time": now})

    st.rerun()

# ─────────────────────────────────────────────
# Quick Symptom Buttons
# ─────────────────────────────────────────────

st.markdown("#### Quick Examples")
quick_cols = st.columns(4)
quick_examples = [
    "fever and headache",
    "stomach pain and vomiting",
    "cough and runny nose",
    "bukhar aur thakaan",
]

for i, example in enumerate(quick_examples):
    with quick_cols[i]:
        if st.button(example, key=f"quick_{i}", use_container_width=True):
            now = datetime.now().strftime("%H:%M")
            st.session_state.messages.append({"role": "user", "text": example, "time": now})
            matched = match_disease(example, df)
            ai_text = get_ai_response(example, matched, st.session_state.language)
            if matched:
                sev = matched["serious"]
                badge_class = {"Low": "badge-low", "Medium": "badge-medium", "High": "badge-high"}.get(sev, "badge-medium")
                badge_label = {"Low": "Low Risk", "Medium": "Moderate Risk", "High": "High Risk"}.get(sev, sev)
                ai_text += f' &nbsp;<span class="{badge_class}">{badge_label}</span>'
            st.session_state.messages.append({"role": "bot", "text": ai_text, "time": now})
            st.rerun()

# ─────────────────────────────────────────────
# Footer
# ─────────────────────────────────────────────

st.markdown("---")
st.markdown(
    "<p style='text-align:center; color:#999; font-size:0.78rem;'>"
    "AI Doctor Chatbot — For informational purposes only. "
    "Always consult a qualified healthcare professional for medical advice."
    "</p>",
    unsafe_allow_html=True,
)
