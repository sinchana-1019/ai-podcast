import streamlit as st
from groq import Groq
from gtts import gTTS
import re,os
from dotenv import load_dotenv
load_dotenv()


groq_key = os.getenv("GROQ_API_KEY") or st.secrets.get("GROQ_API_KEY")

# -------- API KEY --------
client = Groq(api_key=groq_key)

# -------- PAGE CONFIG --------
st.set_page_config(page_title="AI Agent", layout="wide")

# -------- UI STYLE --------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0f172a, #1e293b);
    color: white;
}
section[data-testid="stSidebar"] {
    background-color: #111827;
}
input {
    background-color: #1f2937 !important;
    color: white !important;
}
</style>
""", unsafe_allow_html=True)

# -------- TITLE --------
st.title("🤖 AI Podcast & Chat Agent 🎙️")

st.markdown("""
### 🚀 Your Smart AI Agent
- 💡 Podcast Generator  
- 🎭 Voice Style  
- 💬 Chat + Follow-up  
- 🎤 Voice Output  
""")

# -------- SIDEBAR --------
mode = st.sidebar.selectbox("Select Mode", ["Podcast Generator", "Finance Advisor"])

# -------- CHAT MEMORY --------
if "messages" not in st.session_state:
    st.session_state.messages = []

# -------- CHAT INPUT --------
user_input = st.chat_input("Ask anything...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.spinner("🤖 Thinking..."):
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=st.session_state.messages
        )

    reply = response.choices[0].message.content
    st.session_state.messages.append({"role": "assistant", "content": reply})

# -------- CHAT DISPLAY --------
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f"<div style='text-align:right; color:#22c55e;'>🧑 {msg['content']}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div style='color:#38bdf8;'>🤖 {msg['content']}</div>", unsafe_allow_html=True)

# -------- HIGHLIGHT FUNCTION --------
def highlight(text):
    keywords = ["Host", "Segment", "Conclusion", "Tip"]
    for word in keywords:
        text = re.sub(f"({word})", r"<b style='color:#facc15;'>\\1</b>", text)
    return text

# -------- PODCAST MODE --------
if mode == "Podcast Generator":

    st.subheader("🎧 Generate Podcast")

    topic = st.text_input("Enter Topic")
    duration = st.selectbox("Duration", ["1 min", "3 min", "5 min"])
    tone = st.selectbox("Tone", ["Normal", "Funny", "Motivational"])
    voice_style = st.selectbox("Voice Style", ["Narrator", "Storytelling", "Professional"])

    # 💡 Suggest Topics
    if st.button("💡 Suggest Topics"):
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": "Give 5 trending podcast topics"}]
        )
        st.info(response.choices[0].message.content)

    if st.button("Generate Podcast"):
        if topic:

            prompt = f"Create a {duration} {tone} {voice_style} podcast script about {topic}"

            with st.spinner("🎙 Generating podcast..."):
                response = client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[{"role": "user", "content": prompt}]
                )

            script = response.choices[0].message.content
            st.session_state["script"] = script

            styled_script = highlight(script)

            # 📄 Display
            st.markdown(f"""
            <div style='background:#111827; padding:20px; border-radius:15px;'>
            {styled_script}
            </div>
            """, unsafe_allow_html=True)

            # 📊 Word Count
            words = len(script.split())
            st.write(f"📊 Word Count: {words}")
            st.write(f"⏱ Estimated Time: {words//150} min read")

            # 🎤 Voice
            tts = gTTS(script)
            tts.save("podcast.mp3")
            st.audio("podcast.mp3")

            # 📌 Summary
            if st.button("📌 Summarize"):
                summary_prompt = f"Summarize this in 5 bullet points:\n{script}"
                response = client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[{"role": "user", "content": summary_prompt}]
                )
                st.write(response.choices[0].message.content)

            # 🔄 Regenerate
            if st.button("🔄 Regenerate"):
                response = client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[{"role": "user", "content": prompt}]
                )
                st.write(response.choices[0].message.content)

            # 📥 Download
            st.download_button("⬇ Download Script", script, file_name="podcast.txt")

# -------- FOLLOW-UP QUESTIONS --------
if "script" in st.session_state:
    st.subheader("💬 Ask Follow-up about Podcast")

    follow_up = st.text_input("Ask something about the generated podcast")

    if follow_up:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": st.session_state["script"]},
                {"role": "user", "content": follow_up}
            ]
        )

        st.write(response.choices[0].message.content)