# Model

Folder ini disiapkan untuk model hasil pelatihan yang dipakai aplikasi Streamlit.

Model klasik seperti TF-IDF dengan SVM dapat disimpan sebagai `model.pkl` dan dimuat dari `src/predict.py`. Model transformer yang ukurannya besar sebaiknya tidak langsung dimasukkan ke Git tanpa mempertimbangkan batas ukuran repositori dan kemampuan Streamlit Community Cloud menjalankannya.

Selama model belum selesai dilatih dan dievaluasi, aplikasi hanya menampilkan antarmuka chat dan informasi dataset, tanpa mengklaim bisa memprediksi intent.
