# SPK Pemilihan Mobil Drift Kompetitif - Fuzzy SAW

Web app ini dibuat dengan Streamlit untuk menghitung rekomendasi mobil drift kompetitif menggunakan metode Fuzzy Simple Additive Weighting (Fuzzy SAW).

## Alternatif

- Toyota Supra MK4
- Nissan Silvia S15
- Mazda RX7 FD
- Toyota GT86
- BMW E36

## Kriteria

- Harga Build
- Horsepower
- Handling
- Fleksibilitas Modifikasi
- Ketersediaan Sparepart

## Cara menjalankan di lokal

1. Buka folder project ini di VSCode.
2. Buat virtual environment:

```bash
python -m venv .venv
```

3. Aktifkan virtual environment di PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

4. Install dependency:

```bash
pip install -r requirements.txt
```

5. Jalankan aplikasi:

```bash
streamlit run app.py
```

6. Buka link lokal yang muncul, biasanya:

```text
http://localhost:8501
```

## Cara deploy agar bisa diakses lewat link publik

Cara paling mudah adalah Streamlit Community Cloud:

1. Buat repository GitHub dan upload file `app.py`, `requirements.txt`, dan `README.md`.
2. Buka `https://share.streamlit.io`.
3. Login dan hubungkan akun GitHub.
4. Klik **Create app**.
5. Pilih repository, branch, dan entrypoint file `app.py`.
6. Klik **Deploy**.
7. Setelah selesai, aplikasi akan mendapat link publik dengan domain `streamlit.app`.
