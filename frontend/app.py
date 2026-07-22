import os

import requests
import streamlit as st

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(page_title="Video Transcript RAG Nvidia LLMs and LangChain", layout="wide")
st.title("Video Transcript RAG Nvidia LLMs and LangChain")

# ------------------------
# Session State
# ------------------------

if "doc_id" not in st.session_state:
    st.session_state.doc_id = None

if "messages" not in st.session_state:
    st.session_state.messages = []

# ------------------------
# Sidebar
# ------------------------

with st.sidebar:

    st.header("Load YouTube Video")

    youtube_url = st.text_input(
        "YouTube URL"
    )

    if st.button("Load Transcript"):

        if youtube_url.strip() == "":
            st.error("Please enter a YouTube URL.")

        else:

            with st.spinner("Downloading transcript..."):

                response = requests.post(
                    f"{BACKEND_URL}/get_transcript",
                    json={
                        "url": youtube_url
                    },
                    timeout=300,
                )

            if response.status_code == 200:

                data = response.json()
                print("data=================>", data)

                st.session_state.doc_id = data["video_transcript_id"]

                st.success("Transcript loaded successfully!")

                st.write(
                    f"Chunks: {data['total_chunks']}"
                )

            else:

                st.error(response.text)

# ------------------------
# Chat History
# ------------------------

# for message in st.session_state.messages:

#     with st.chat_message(message["role"]):
#         st.markdown(message["content"])

# ------------------------
# Chat Input
# ------------------------

question = st.chat_input(
    "Ask a question..."
)

if question:
    if st.session_state.doc_id is None:

        st.warning(
            "Load a YouTube transcript first."
        )

    else:

        st.session_state.messages.append(
            {
                "role": "user",
                "content": question,
            }
        )

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                response = requests.post(
                    f"{BACKEND_URL}/chat",
                    json={
                        "doc_id": st.session_state.doc_id,
                        "question": question,
                    },
                    timeout=300,
                )

                if response.status_code == 200:

                    answer = response.json()["answer"]

                else:

                    answer = "Something went wrong."

                st.markdown(answer)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer,
            }
        )
