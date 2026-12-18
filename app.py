import streamlit as st
from google import genai

# 1. Mobile-Friendly Page Setup
st.set_page_config(page_title="AI Story & Debate Arena", page_icon="🧠", layout="centered")
st.title("🧠 AI Story & Debate Arena")
st.caption("Learn complex topics in seconds or debate famous AI personas!")

# 2. Connect Gemini AI via Secrets
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

from groq import Groq
groq_client = Groq(api_key=st.secrets["GROQ_API_KEY"])

def ask_ai(prompt_text):
    # 1. Try Groq first (ultra-fast, no 503 overload spikes)
    try:
        models = [m.id for m in groq_client.models.list().data if "whisper" not in m.id and "guard" not in m.id and "tts" not in m.id]
        active_model = models[0] if models else "llama-3.1-8b-instant"
        chat = groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt_text}],
            model=active_model
        )
        return chat.choices[0].message.content
    except Exception as groq_err:
        # 2. Fallback to Gemini if Groq fails
        try:
            res = client.models.generate_content(model="gemini-3.8-flash", contents=prompt_text)
            return res.text
        except Exception as gem_err:
            return f"⚠️ Groq Error: {groq_err} | Gemini Error: {gem_err}"

# 3. Two Fun Modes Using Tabs
tab1, tab2 = st.tabs(["⚡ Explain Like I'm 10", "⚔️ AI Debate Arena"])

# --- TAB 1: EXPLAIN LIKE I'M 10 ---
with tab1:
    topic = st.text_input("Enter any tough topic:", placeholder="e.g., Quantum Computing, Black Holes, Crypto, AI Agents")
    col1, col2 = st.columns(2)
    style = col1.selectbox("Pick an Analogy Style:", ["Cricket & Sports 🏏", "Gaming & GTA 🎮", "Bollywood Movie 🎬", "Simple 10-Year-Old Story 🧸"])
    lang = col2.selectbox("Language:", ["English", "Hinglish", "Hindi", "Gujarati"])

    if st.button("🚀 Explain It Now!", use_container_width=True):
        if topic.strip():
            with st.spinner("Creating your custom story..."):
                prompt = (
                    f"You are a brilliant storyteller. Explain '{topic}' to a beginner using a fun, vivid analogy based on {style}. "
                    f"Write in {lang}. Keep it engaging, use bullet points, and end with 1 mind-blowing fun fact."
                )
                st.markdown(ask_ai(prompt))
        else:
            st.warning("Type a topic first!")

# --- TAB 2: AI DEBATE ARENA ---
with tab2:
    c1, c2 = st.columns([2, 1])
    persona = c1.selectbox(
        "Choose Your Opponent:",
        ["Elon Musk (Tech Visionary)", "Tony Stark / Iron Man", "Strict Supreme Court Judge", "Skeptical Shark Tank Investor"]
    )
    if c2.button("🔄 Reset Debate", use_container_width=True):
        st.session_state.debate_chat = []
        st.rerun()

    if "debate_chat" not in st.session_state:
        st.session_state.debate_chat = [
            {"role": "assistant", "content": "State your opinion or pitch an idea—let's see if you can win this debate!"}
        ]

    for msg in st.session_state.debate_chat:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_arg = st.chat_input("Type your argument here...")
    if user_arg:
        st.session_state.debate_chat.append({"role": "user", "content": user_arg})
        with st.chat_message("user"):
            st.markdown(user_arg)

        history_text = "\n".join([f"{m['role'].upper()}: {m['content']}" for m in st.session_state.debate_chat[-6:]])
        debate_prompt = (
            f"You are roleplaying as {persona} in a lively, witty debate. "
            f"Challenge the user's latest argument sharply in character (3-4 sentences max), poke holes in their logic, "
            f"and ask a tough counter-question.\n\nConversation so far:\n{history_text}"
        )
        with st.chat_message("assistant"):
            with st.spinner(f"{persona.split('(')[0].strip()} is thinking..."):
                reply = ask_ai(debate_prompt)
                st.markdown(reply)
                st.session_state.debate_chat.append({"role": "assistant", "content": reply})
