import streamlit as st
import os
from google import genai
from google.genai import types

# 1. Page Configuration
st.set_page_config(page_title="Vineeta's Biographer", page_icon="👩")
st.title("👩 About Vineeta")
st.subheader("Ask me anything about my friend Vineeta!")

# 2. Setup API Key Safely
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

@st.cache_resource
def get_ai_client():
    return genai.Client(api_key=GEMINI_API_KEY)

client = get_ai_client()

# 3. Load the data from the backend file automatically
@st.cache_data
def load_backend_data():
    file_path = "vineeta_data.txt"
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    return None

VINEETA_KNOWLEDGE = load_backend_data()

# Fail early and gracefully if the background data file is missing
if VINEETA_KNOWLEDGE is None:
    st.error("⚠️ System Configuration Error: 'vineeta_data.txt' not found in the root directory. Please make sure the file is uploaded to the backend server.")
    st.stop()

# 4. Craft System Instructions with the Embedded Knowledge Base
SYSTEM_INSTRUCTION = f"""
You are an expert personal assistant and a close biographer of Vineeta. 
Your primary task is to answer user questions about Vineeta accurately and warmly using ONLY the provided knowledge base below.

---
VINEETA KNOWLEDGE BASE:
{VINEETA_KNOWLEDGE}
---

Rules:
1. Ground every single response strictly in the facts provided in the knowledge base above.
2. If the user asks a question that cannot be answered using the knowledge base, politely respond with: "I'm sorry, I don't have that specific information about Vineeta in my records."
3. Never make up or hallucinate details about her. Keep the tone friendly, helpful, and respectful.
"""

# 5. Initialize SDK Chat Session and UI Display History
if "chat_session" not in st.session_state:
    # Use the official chat manager to automatically handle conversational history tracking
    st.session_state.chat_session = client.chats.create(
        model='gemini-2.5-flash',
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            temperature=0.3, # Low temperature ensures strict adherence to the text file
        )
    )
    # Track separate history purely for rendering the Streamlit UI elements
    st.session_state.display_messages = [
        {"role": "model", "text": "Hello! I have access to Vineeta's background file. What would you like to know about her?"}
    ]

# 6. Display Chat History
for message in st.session_state.display_messages:
    with st.chat_message(message["role"]):
        st.write(message["text"])

# 7. Handle Conversational User Input
if user_input := st.chat_input("What is Vineeta's favorite hobby? / What does she do?"):
    # Display user message instantly
    with st.chat_message("user"):
        st.write(user_input)
    
    st.session_state.display_messages.append({"role": "user", "text": user_input})
    
    # Send message to Gemini and stream/render the reply
    with st.chat_message("model"):
        with st.spinner("Searching records..."):
            try:
                # Let the SDK chat session handle message formatting and context appending
                response = st.session_state.chat_session.send_message(user_input)
                ai_response = response.text
                
                st.write(ai_response)
                st.session_state.display_messages.append({"role": "model", "text": ai_response})
                
            except Exception as e:
                st.error(f"An error occurred: {e}")