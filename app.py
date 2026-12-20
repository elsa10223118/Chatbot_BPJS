from pathlib import Path

import pandas as pd
import streamlit as st

from src.predict import predict_intent

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "data" / "dataset_chatbot_layanan_kesehatan_v01.csv"


@st.cache_data
def load_dataset() -> pd.DataFrame | None:
    if not DATASET_PATH.exists():
        return None
    return pd.read_csv(DATASET_PATH)


st.set_page_config(
    page_title="Chatbot BPJS",
    page_icon="💬",
    layout="centered",
)

st.title("Chatbot BPJS")
st.write(
    "Tanyakan informasi administratif seputar layanan BPJS Kesehatan. "
    "Chatbot ini tidak memberikan konsultasi medis."
)

dataset = load_dataset()

with st.sidebar:
    st.header("Dataset")
    if dataset is None:
        st.caption("Dataset belum ditambahkan ke folder data.")
    else:
        st.metric("Total contoh", len(dataset))
        st.metric("Jumlah intent", dataset["intent"].nunique())
    st.caption("Model prediksi akan dihubungkan sesudah tahap pemodelan selesai.")

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Halo, silakan tanyakan informasi layanan BPJS Kesehatan.",
        }
    ]

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input("Tulis pertanyaanmu di sini")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    intent, answer = (None, None)
    if dataset is not None:
        intent, answer = predict_intent(question, dataset)

    if answer is None:
        response = (
            "Dataset dan model prediksi intent belum terhubung, jadi pertanyaan "
            "ini belum bisa dijawab otomatis."
        )
    else:
        response = answer

    st.session_state.messages.append({"role": "assistant", "content": response})
    with st.chat_message("assistant"):
        st.markdown(response)
        if intent:
            st.caption(f"Intent terprediksi: {intent}")
