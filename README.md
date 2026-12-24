# Chatbot BPJS

Repositori Tugas Besar Pemrosesan Teks dan Suara Bahasa (NLP) Kelompok 1, IF VII B, STT Cipasung.

Proyek ini membangun chatbot informasi layanan BPJS Kesehatan berbasis klasifikasi intent. Pengguna menulis pertanyaan dalam Bahasa Indonesia, model memprediksi intent pertanyaan tersebut, lalu sistem menampilkan jawaban yang terpetakan untuk intent itu. Informasi yang diberikan bersifat administratif, bukan konsultasi medis.

## Anggota

- Sahrul Jamil (10223024)
- Adha Fadhil Muhammad
- Elsa Hendrayani

## Dataset

Dataset ada di folder `data/` dengan kolom `text` untuk pertanyaan pengguna, `intent` untuk label maksud pertanyaan, `answer` untuk jawaban chatbot, dan `group_id` untuk kelompok skenario. Totalnya 1.100 contoh, yaitu 22 intent dengan 50 contoh per intent, dibagi per kelompok skenario menjadi 880 data latih dan 220 data uji beserta hasil preprocessing dua jalurnya. Pemetaan intent ke jawaban ada di `data/intent_to_answer.json`.

## Menjalankan Aplikasi Streamlit

Pasang dependensi lalu jalankan aplikasi dari root repositori:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Model TF-IDF dengan SVM yang sudah dilatih ada di `models/model_tfidf_svm.pkl` dan pemanggilannya dibungkus `predict_intent` di `src/predict.py`. Rincian serah terima model untuk interface dan deployment ada di `docs/serah-terima-model.md`. Model pembanding IndoBERT diterbitkan di https://huggingface.co/sahruljamil/chatbot-bpjs-indobert.

Panduan menghubungkan repositori ini ke Streamlit Community Cloud ada di `docs/deployment-streamlit.md`.

## Rencana Berikutnya

- Menghubungkan model ke interface Streamlit dan menyelesaikan demo deployment.
- Menyusun laporan akhir dan bahan presentasi.

## Struktur Repositori

```text
.
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml.example
├── app.py
├── data/
│   └── README.md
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
