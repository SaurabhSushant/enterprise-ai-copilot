import streamlit as st
import requests
import pandas as pd

import os
from dotenv import load_dotenv

load_dotenv()
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

st.title("Enterprise AI Copilot")
st.caption("Ask questions about company documents and business data.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input("Ask something...")

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    f"{API_BASE_URL}/copilot",
                    json={"question": question},
                    timeout=120
                )
                response.raise_for_status()
                data = response.json()

                answer = data["answer"]
                st.write(answer)
                st.caption(f"Task: {data['task']}")

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except requests.RequestException as e:
                st.error(f"API error: {e}")



                st.divider()

st.subheader("Sales Dashboard")

df = pd.read_csv("data/sales.csv")

st.write("Sales Data")
st.dataframe(df)

st.write("Sales by Product")

sales_by_product = df.groupby("product")["sales"].sum()

st.bar_chart(sales_by_product)





st.divider()

st.subheader("Upload Company Documents")

uploaded_file = st.file_uploader(
    "Choose a PDF",
    type=["pdf"]
)

if uploaded_file is not None:
    if st.button("Upload and Process"):
        with st.spinner("Processing document..."):
            response = requests.post(
               f"{API_BASE_URL}/upload-document",
                files={
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        "application/pdf"
                    )
                },
                timeout=300
            )

            if response.status_code == 200:
                st.success("Document uploaded successfully!")
            else:
                st.error("Upload failed.")