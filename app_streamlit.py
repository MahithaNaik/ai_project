import streamlit as st
import requests
from PyPDF2 import PdfReader # pyright: ignore[reportMissingImports]
import pandas as pd
from docx import Document # pyright: ignore[reportMissingImports]
import os
from dotenv import load_dotenv # pyright: ignore[reportMissingImports]

# Load env variables
load_dotenv()

# Page config
st.set_page_config(page_title="AI File Assistant", layout="wide")

# Custom CSS (modern dark UI)
st.markdown("""
<style>
.main {
    background-color: #0E1117;
}
h1, h2, h3 {
    color: #ffffff;
}
.stTextInput>div>div>input {
    border-radius: 10px;
}
.stButton button {
    border-radius: 10px;
    background-color: #4CAF50;
    color: white;
}
.block-container {
    padding: 2rem;
}
</style>
""", unsafe_allow_html=True)

# Title
st.markdown("<h1 style='text-align: center;'>🤖 AI File Assistant</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: gray;'>Upload your file and ask anything instantly</p>", unsafe_allow_html=True)

# API setup
API_URL = "https://api.groq.com/openai/v1/chat/completions"
API_KEY = os.getenv("GROQ_API_KEY")

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# Layout
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("📂 Upload File")
    uploaded_file = st.file_uploader("", type=["pdf", "docx", "xlsx", "txt"])

text = ""

# File processing
if uploaded_file is not None:
    with col1:
        st.success("File uploaded successfully")

    if uploaded_file.name.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text

    elif uploaded_file.name.endswith(".docx"):
        doc = Document(uploaded_file)
        for para in doc.paragraphs:
            text += para.text + "\n"

    elif uploaded_file.name.endswith(".xlsx"):
        df = pd.read_excel(uploaded_file)
        text = df.to_string(index=False)

    elif uploaded_file.name.endswith(".txt"):
        text = uploaded_file.read().decode("utf-8")

    # Limit text size
    text = text[:4000]

    with col2:
        st.subheader("💬 Ask Questions")
        user_question = st.text_input("Type your question...")

        if user_question:
            if not API_KEY:
                st.error("API Key not found. Check your .env file.")
            else:
                with st.spinner("Thinking..."):
                    prompt = f"""
Answer ONLY from the given document.

Document:
{text}

Question:
{user_question}
"""

                    data = {
                        "model": "llama-3.1-8b-instant",
                        "messages": [
                            {"role": "user", "content": prompt}
                        ]
                    }

                    response = requests.post(API_URL, headers=headers, json=data)

                    # Debug info (helps with errors like 401)
                    if response.status_code != 200:
                        st.error(f"API Error {response.status_code}")
                        st.text(response.text)
                    else:
                        result = response.json()
                        if "choices" in result:
                            answer = result["choices"][0]["message"]["content"]

                            st.markdown("### ✅ Answer")
                            st.markdown(f"""
                            <div style='background-color:#1E1E1E;padding:15px;border-radius:10px'>
                            {answer}
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.error("Unexpected response format")