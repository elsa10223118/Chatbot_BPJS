import json
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

from src.preprocessing import preprocess_klasik

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "model_tfidf_svm.pkl"
ANSWER_PATH = BASE_DIR / "data" / "intent_to_answer.json"


@lru_cache(maxsize=1)
def load_model():
    """Muat pipeline TF-IDF dengan SVM satu kali saja.

    File model dibuat dengan scikit-learn 1.6.1, jadi versi yang sama
    dipatok di requirements.txt. File pickle hanya boleh dimuat dari
    repositori kelompok ini sendiri.
    """
    return joblib.load(MODEL_PATH)


@lru_cache(maxsize=1)
def load_intent_to_answer() -> dict:
    with ANSWER_PATH.open(encoding="utf-8") as handle:
        return json.load(handle)


def predict_intent(question: str, dataset: pd.DataFrame | None = None):
    """Prediksi intent pertanyaan pengguna dan ambil jawabannya.

    Kontraknya: input satu string pertanyaan, pertanyaan dibersihkan
    dengan preprocess_klasik yang sama persis dengan pelatihan, model
    memprediksi intent, lalu jawaban diambil dari
    data/intent_to_answer.json. Argumen dataset dipertahankan untuk
    kompatibilitas pemanggilan lama dan dipakai sebagai cadangan bila
    pemetaan jawaban tidak memuat intent terprediksi.

    Return:
        Tuple (intent, answer). Keduanya None bila pertanyaan kosong
        atau hasil preprocessing kosong.
    """
    if not str(question).strip():
        return None, None

    teks_bersih = preprocess_klasik(question)
    if not teks_bersih:
        return None, None

    intent = str(load_model().predict([teks_bersih])[0])
    answer = load_intent_to_answer().get(intent)

    if answer is None and dataset is not None and not dataset.empty:
        cocok = dataset.loc[dataset["intent"] == intent, "answer"]
        if not cocok.empty:
            answer = str(cocok.iloc[0])

    return intent, answer
