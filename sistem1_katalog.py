import os, sqlite3
from datetime import datetime

BASE_DIR = "StudioNovel_Data"
KATALOG_DB = os.path.join(BASE_DIR, "katalog_induk.db")

def init_katalog():
    os.makedirs(os.path.join(BASE_DIR, "proyek"), exist_ok=True)
    conn = sqlite3.connect(KATALOG_DB)
    conn.execute("CREATE TABLE IF NOT EXISTS novel (id TEXT PRIMARY KEY, judul TEXT, folder TEXT)")
    conn.commit()
    conn.close()

def tambah_novel_otomatis(judul, teks_mentah):
    nid = "nov_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:18]
    folder = os.path.join(BASE_DIR, "proyek", nid)
    for sub in ["memori", "wajah", "suara", "aset_adegan", "output_film"]:
        os.makedirs(os.path.join(folder, sub), exist_ok=True)

    # Simpan teks berurutan ke SQLite khusus novel ini
    conn = sqlite3.connect(os.path.join(folder, "memori", "cerita.db"))
    conn.execute("CREATE TABLE alur (no INTEGER PRIMARY KEY AUTOINCREMENT, teks TEXT, ringkasan TEXT)")
    for paragraf in [p.strip() for p in teks_mentah.split("\n") if p.strip()]:
        conn.execute("INSERT INTO alur (teks, ringkasan) VALUES (?, ?)", (paragraf, paragraf[:80]))
    conn.commit()
    conn.close()

    # Daftarkan ke Rak Beranda
    conn_k = sqlite3.connect(KATALOG_DB)
    conn_k.execute("INSERT INTO novel VALUES (?, ?, ?)", (nid, judul, folder))
    conn_k.commit()
    conn_k.close()
    return nid, folder
