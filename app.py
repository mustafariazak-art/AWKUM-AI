import os
import pandas as pd
import streamlit as st
from google import genai
from google.genai import types

# ---------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="AWKUM Timergara Campus Assistant",
    page_icon="🎓",
    layout="centered",
)

DATA_PATH = os.path.join("data", "High_Quality_IF_THEN_Rules.xlsx")
MODEL_NAME = "gemini-3.5-flash-lite"


# ---------------------------------------------------------
# Load & Format Knowledge Base from Excel
# ---------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_knowledge_base(excel_path: str) -> tuple[str, int, list[str]]:
    df = pd.read_excel(excel_path)
    df = df.dropna(subset=["IF_Condition_1", "THEN_Answer"])

    qa_blocks = []
    sample_questions = []

    for idx, row in df.iterrows():
        q1 = str(row["IF_Condition_1"]).strip()
        a = str(row["THEN_Answer"]).strip()
        qa_blocks.append(f"Q{idx + 1}: {q1}\nA{idx + 1}: {a}")
        if idx in (0, 1, 7, 101, 104):
            sample_questions.append(q1)

    return "\n\n".join(qa_blocks), len(qa_blocks), sample_questions


# ---------------------------------------------------------
# Initialize Gemini Client
# ---------------------------------------------------------
def get_gemini_client() -> genai.Client | None:
    api_key = None
    try:
        api_key = st.secrets.get("GEMINI_API_KEY")
    except Exception:
        pass

    if not api_key:
        api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key or api_key == "your-gemini-api-key-here":
        return None

    return genai.Client(api_key=api_key)


# ---------------------------------------------------------
# Sidebar
# ---------------------------------------------------------
with st.sidebar:
    st.title("🎓 AWKUM Timergara")
    st.caption("Abdul Wali Khan University Mardan — Timergara Campus Helpdesk")
    st.divider()

    if not os.path.exists(DATA_PATH):
        st.error(f"Dataset not found at `{DATA_PATH}`.")
        st.stop()

    kb_text, total_rules, sample_questions = load_knowledge_base(DATA_PATH)
    st.success(f"Knowledge Base Loaded: **{total_rules} Q&A Rules**")

    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.markdown("**Sample Questions:**")
    for q in sample_questions:
        if st.button(q, key=f"sample_{hash(q)}", use_container_width=True):
            st.session_state.pending_prompt = q


# ---------------------------------------------------------
# Main Chat UI
# ---------------------------------------------------------
st.title("🎓 AWKUM Timergara AI Assistant")
st.write(
    "Ask anything about **scholarships, admissions, documents, class timings, exams, and campus rules** at AWKUM Timergara Campus."
)

client = get_gemini_client()
if client is None:
    st.warning(
        "**GEMINI_API_KEY is missing.**\n\n"
        "- **On Streamlit Cloud:** Go to *App Settings → Secrets* and add `GEMINI_API_KEY = 'your_key'`.\n"
        "- **Locally:** Add `GEMINI_API_KEY = 'your_key'` inside `.streamlit/secrets.toml`."
    )
    st.stop()

SYSTEM_INSTRUCTION = f"""You are the official virtual helpdesk assistant for Abdul Wali Khan University Mardan (AWKUM), Timergara Campus.

STRICT RULES:
1. Answer student and visitor questions using ONLY the verified Knowledge Base provided below.
2. Understand natural variations, typos, Roman Urdu / Urdu-English mixed phrasing, or follow-up questions, and match them accurately to the relevant rules in the Knowledge Base.
3. Combine relevant points cleanly if a question touches on multiple rules in the Knowledge Base.
4. Keep answers clear, polite, well-structured, and concise.
5. If the requested information is NOT covered anywhere in the Knowledge Base, politely state:
   "I don't have confirmed information about that in the AWKUM Timergara Campus knowledge base. Please contact the campus administration or relevant department office directly."
6. NEVER invent dates, fees, phone numbers, or policies that are not in the Knowledge Base.

--- AWKUM TIMERGARA KNOWLEDGE BASE ({total_rules} RULES) ---
{kb_text}
"""

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Assalam-o-Alaikum! Welcome to the **AWKUM Timergara Campus** AI Assistant. How can I help you today?",
        }
    ]

# Display existing chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Handle either chat input or a clicked sidebar sample question
user_prompt = st.chat_input("Ask a question about AWKUM Timergara...")
if "pending_prompt" in st.session_state and st.session_state.pending_prompt:
    user_prompt = st.session_state.pending_prompt
    del st.session_state.pending_prompt

if user_prompt:
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    with st.chat_message("user"):
        st.markdown(user_prompt)

    # Build multi-turn conversation history for Gemini
    conversation_contents = []
    for m in st.session_state.messages:
        role = "user" if m["role"] == "user" else "model"
        conversation_contents.append(
            types.Content(role=role, parts=[types.Part.from_text(text=m["content"])])
        )

    with st.chat_message("assistant"):
        with st.spinner("Searching AWKUM Timergara knowledge base..."):
            try:
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=conversation_contents,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        temperature=0.2,
                    ),
                )
                reply = response.text or "Sorry, I could not generate a response."
            except Exception as e:
                reply = f"⚠️ API Error: {e}"

            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
