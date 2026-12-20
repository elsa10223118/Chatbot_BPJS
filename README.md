# Chatbot BPJS

Repositori Tugas Besar Pemrosesan Teks dan Suara Bahasa (NLP) Kelompok 1, IF VII B, STT Cipasung.

Proyek ini membangun chatbot informasi layanan BPJS Kesehatan berbasis klasifikasi intent. Pengguna menulis pertanyaan dalam Bahasa Indonesia, model memprediksi intent pertanyaan tersebut, lalu sistem menampilkan jawaban yang terpetakan untuk intent itu. Informasi yang diberikan bersifat administratif, bukan konsultasi medis.

## Anggota

- Sahrul Jamil (10223024)
- Adha Fadhil Muhammad
- Elsa Hendrayani

## Dataset

Dataset awal disusun manual oleh kelompok dan tersimpan di:

```text
data/dataset_chatbot_layanan_kesehatan_v01.csv
```

Dataset berisi 255 baris dengan 17 intent, masing-masing intent memiliki 15 contoh pertanyaan. Kolomnya adalah `text` untuk pertanyaan pengguna, `intent` untuk label maksud pertanyaan, dan `answer` untuk jawaban chatbot.

Dataset dapat dimuat langsung dari Google Colab tanpa Google Drive:

```python
import pandas as pd

URL_DATASET = 'https://raw.githubusercontent.com/elsa10223118/Chatbot_BPJS/main/data/dataset_chatbot_layanan_kesehatan_v01.csv'
df_raw = pd.read_csv(URL_DATASET)
df_raw.head(3)
```

## Progress

Tahap data sudah dikerjakan, meliputi audit data awal, data cleaning, split terstratifikasi 80 banding 20, preprocessing dua jalur untuk model klasik dan transformer, serta augmentasi parafrase khusus data latih.

Pembagian awal menghasilkan 204 baris data latih dan 51 baris data uji. Sesudah augmentasi parafrase dan penyaringan, data latih menjadi 816 baris, sedangkan data uji tetap 51 baris asli agar evaluasi tidak bocor.

## Menjalankan Aplikasi Streamlit

Pasang dependensi lalu jalankan aplikasi dari root repositori:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Aplikasi awal ini sudah memuat dataset dan menyediakan antarmuka chat. Prediksi intent akan dihubungkan sesudah model selesai dilatih dan disimpan di folder `models`.

Panduan menghubungkan repositori ini ke Streamlit Community Cloud ada di `docs/deployment-streamlit.md`.

## Rencana Berikutnya

- Melatih dan membandingkan TF-IDF dengan SVM dan IndoBERT.
- Mengevaluasi model dengan accuracy, precision, recall, F1 score, confusion matrix, dan error analysis.
- Memilih model terbaik dan menghubungkan intent terprediksi ke jawaban chatbot.
- Menyelesaikan demo deployment dan menyusun laporan akhir.

## Struktur Repositori

```text
.
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml.example
├── app.py
├── data/
│   ├── README.md
│   └── dataset_chatbot_layanan_kesehatan_v01.csv
├── docs/
│   └── deployment-streamlit.md
├── models/
│   └── README.md
├── notebooks/
│   └── README.md
├── src/
│   ├── __init__.py
│   ├── predict.py
│   └── preprocessing.py
├── .gitignore
├── README.md
└── requirements.txt
```
