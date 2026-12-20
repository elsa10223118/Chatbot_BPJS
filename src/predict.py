from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "model.pkl"


def predict_intent(question: str, dataset: pd.DataFrame):
    """
    Titik integrasi model prediksi intent.

    Fungsi ini sengaja belum mengembalikan prediksi sebelum model selesai
    dilatih dan dievaluasi. Sesudah model tersedia, muat model dari
    MODEL_PATH, prediksi intent dari question, lalu ambil jawaban pertama
    pada dataset yang intent-nya sama dengan hasil prediksi.

    Return:
        Tuple (intent, answer). Keduanya None selama model belum terhubung.
    """
    _ = question
    _ = dataset
    _ = MODEL_PATH
    return None, None
