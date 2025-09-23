import streamlit as st
import requests

API_URL = "https://mindmitra-backend.onrender.com"  # backend URL

st.set_page_config(page_title="MindMitra Chatbot", page_icon="💬")

st.title("💬 Mental Health Chatbot")

# --- Allowed User IDs ---
ALLOWED_USERS = ["test", "Rohit", "rani",'admin','sn202']  # <-- Add allowed IDs here

# --- Initialize session state ---
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Function to load history from backend ---
def load_history(user_id: str):
    resp = requests.post(f"{API_URL}/history/{user_id}")
    if resp.status_code == 200:
        data = resp.json()
        st.session_state.messages = data.get("messages", [])
    else:
        st.session_state.messages = []

# --- Step 1: Login screen ---
if st.session_state.user_id is None:
    user_id = st.text_input("Enter your User ID to start chatting:")
    if st.button("Start Chat") and user_id.strip():
        user_id = user_id.strip()
        if user_id not in ALLOWED_USERS:
            st.error("🚫 Access denied. You are not allowed to use this chatbot.")
        else:
            st.session_state.user_id = user_id
            load_history(st.session_state.user_id)
            st.rerun()  # reload the app with user_id
else:
    # --- Step 2: Chat screen ---
    st.write(f"👤 Logged in as: `{st.session_state.user_id}`")

    # Option to reset chat
    if st.button("🗑️ Reset Conversation"):
        st.session_state.messages = []
        # (Optional) call backend endpoint to clear DB for this user
        # requests.post(f"{API_URL}/reset/{st.session_state.user_id}")
        st.success("Conversation reset!")
        st.rerun()

    # Display past messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Input box for new message
    if prompt := st.chat_input("Type your message..."):
        # Show user msg
        st.chat_message("user").markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Send to backend
        payload = {"user_id": st.session_state.user_id, "message": prompt}
        with st.spinner("Thinking..."):
            resp = requests.post(f"{API_URL}/chat", json=payload)

        if resp.status_code == 200:
            reply = resp.json()["reply"]
        else:
            reply = "⚠️ Error: Could not get response."

        # Show AI msg
        st.chat_message("ai").markdown(reply)
        st.session_state.messages.append({"role": "ai", "content": reply})
