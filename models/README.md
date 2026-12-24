# Model

Folder ini berisi model hasil pelatihan yang dipakai aplikasi Streamlit.

## model_tfidf_svm.pkl

Pipeline TF-IDF dengan SVM yang sudah dilatih, berisi `TfidfVectorizer`
dan `LinearSVC` dalam satu file. Model dilatih pada 880 data latih dan
dievaluasi pada 220 data uji yang sama dengan model pembanding IndoBERT.

Hasil evaluasi data uji internal:

- Accuracy 0,9545
- Precision macro 0,9614
- Recall macro 0,9545
- F1 macro 0,9542
- Kesalahan 10 dari 220
- Ukuran model sekitar 0,08 MB

Parameter terpilih dari tuning cross-validation per kelompok skenario pada
data latih adalah n-gram 1-1, `sublinear_tf=False`, dan `C=0,5`.

Input pengguna wajib dibersihkan dulu dengan `preprocess_klasik` dari
`src/preprocessing.py`, karena model dilatih memakai kolom
`text_classical`. Pemanggilan yang benar sudah dibungkus di
`src/predict.py` lewat fungsi `predict_intent`.

File model dibuat dengan scikit-learn 1.6.1 dan versi itu dipatok di
`requirements.txt`. File pickle hanya boleh dimuat dari repositori
kelompok ini sendiri, jangan memuat file pickle dari sumber lain.

## Model pembanding IndoBERT

IndoBERT hasil fine-tuning tidak dimasukkan ke Git karena ukurannya
sekitar 475 MB. Model itu diterbitkan di Hugging Face pada
https://huggingface.co/sahruljamil/chatbot-bpjs-indobert dan berperan
sebagai model pembanding. Hasilnya praktis seri dengan TF-IDF dan SVM
pada data uji internal, yaitu accuracy 0,9545 dan F1 macro 0,9535,
sehingga model klasik yang jauh lebih kecil dan cepat ini yang dipakai
untuk deployment Streamlit.

Rincian serah terima model ada di `docs/serah-terima-model.md`.
