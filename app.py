import streamlit as st
import time
import google.generativeai as genai

# --- Configuration ---
st.set_page_config(page_title="Community Health Assistant", page_icon="🏥")

# --- Safety Layer & Sidebar ---
st.warning("⚠️ **DISCLAIMER: I am an AI, not a doctor. This is for information only. If you are feeling unwell, please visit a clinic.**")

with st.sidebar:
    st.header("🔑 API Configuration")
    api_key = st.text_input("Enter Gemini API Key", type="password")
    
    st.header("🚑 Emergency Numbers")
    st.markdown("""
    - **Ambulance**: 112
    - **Health Hotline**: 119
    """)
    
    st.header("🏥 Clinic Locations")
    st.markdown("""
    - **Central Clinic**: Main St, Town Center
    - **North Village Post**: North Rd, District 4
    - **Mobile Unit**: Visits weekly on Tuesdays
    """)

# --- Logic (Gemini API) ---
def get_gemini_response(prompt, api_key):
    """
    Fetches response from Gemini API if key is provided.
    Otherwise, returns a prompt to enter the key.
    """
    if not api_key:
        return "⚠️ Please enter your Gemini API Key in the sidebar to get a live response."
    
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.0-flash')
        
        # System Prompt Injection
        system_prompt = """
        You are a helpful public health assistant. 
        Answer in short, simple sentences (approx. 6th-grade reading level). 
        Focus on prevention, hygiene, and when to see a doctor. 
        Do not use complex medical terms. 
        Format strictly as bullet points.
        NEVER diagnose a specific user. 
        If asked about symptoms, suggest visiting a clinic.
        """
        
        full_prompt = f"{system_prompt}\n\nUser Question: {prompt}"
        
        with st.spinner("Consulting the AI..."):
            response = model.generate_content(full_prompt)
            return response.text
            
    except Exception as e:
        return f"❌ Error: {str(e)}"

# --- Chat Interface ---
st.title("Community Health Assistant")

# Initialize session state for messages
if "messages" not in st.session_state:
    st.session_state.messages = []

# Topic Shortcuts
col1, col2, col3 = st.columns(3)

def handle_shortcut(question):
    st.session_state.messages.append({"role": "user", "content": question})
    response = get_gemini_response(question, api_key)
    st.session_state.messages.append({"role": "assistant", "content": response})

with col1:
    if st.button("🦟 Malaria Signs"):
        handle_shortcut("What are the signs of Malaria?")

with col2:
    if st.button("💧 Cholera Prevention"):
        handle_shortcut("How can I prevent Cholera?")

with col3:
    if st.button("👶 Child Nutrition"):
        handle_shortcut("Tell me about child nutrition.")

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat Input
if prompt := st.chat_input("Type your health question here..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Generate response
    with st.chat_message("assistant"):
        response = get_gemini_response(prompt, api_key)
        st.markdown(response)
    
    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": response})
