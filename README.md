# Time-Windowed Cloud Data Platform (IPSD)

USGS API -> PySpark (Colab) -> Supabase PostgreSQL -> Streamlit Cloud

- Repository GitHub: **\_\_**
- Aplikasi Streamlit: **\_\_**

## Cara menjalankan

1. Supabase: buat project, jalankan `schema.sql` di SQL Editor, salin URI **Session pooler** (Connect).
2. Colab: upload notebook, tambah Secret `SUPABASE_DB_URL`, aktifkan Notebook access, Run all.
3. GitHub: push `app.py`, `requirements.txt`, `schema.sql`, notebook, `README.md`.
4. share.streamlit.io: New app, pilih `app.py`, isi Secrets:
   `SUPABASE_DB_URL = "postgresql://postgres.<ref>:<password>@<host>.pooler.supabase.com:5432/postgres"`

Jangan commit password. Karakter khusus pada password harus di-URL-encode.
