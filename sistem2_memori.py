import os, sqlite3, requests
from konfigurasi import API_KEY_TEKS

def kelola_alur_dan_sambung(folder_proyek, teks_ketik_baru="", mode_sambung_ai=False):
    db_path = os.path.join(folder_proyek, "memori", "cerita.db")
    conn = sqlite3.connect(db_path)
    semua_data = conn.execute("SELECT no, teks, ringkasan FROM alur ORDER BY no ASC").fetchall()

    ingatan_utuh = " -> ".join([row[2] for row in semua_data])
    potongan_terakhir = semua_data[-1][1] if semua_data else ""

    if teks_ketik_baru.strip():
        conn.execute("INSERT INTO alur (teks, ringkasan) VALUES (?, ?)", (teks_ketik_baru, teks_ketik_baru[:80]))
        conn.commit()
        nomor_baru = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        teks_aktif = teks_ketik_baru
    elif mode_sambung_ai:
        prompt_sambung = (
            f"Ingatan keseluruhan novel dari awal: {ingatan_utuh}\n"
            f"Kalimat terakhir sebelum berhenti: {potongan_terakhir}\n"
            "Tugas: Lanjutkan cerita tepat setelah kalimat terakhir secara berurutan (1 paragraf sinematik)."
        )
        teks_aktif = panggil_api_teks(prompt_sambung)
        conn.execute("INSERT INTO alur (teks, ringkasan) VALUES (?, ?)", (teks_aktif, teks_aktif[:80]))
        conn.commit()
        nomor_baru = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    else:
        nomor_baru = semua_data[-1][0] if semua_data else 1
        teks_aktif = potongan_terakhir

    conn.close()
    return {"nomor_adegan": nomor_baru, "ingatan_utuh": ingatan_utuh, "teks_aktif": teks_aktif}

def panggil_api_teks(prompt):
    if not API_KEY_TEKS or "ISI_API_KEY" in API_KEY_TEKS:
        return "Langit mendadak gelap gulita, hujan badai turun membasahi jaketnya saat ia berlari menembus gang sempit."
    try:
        url = f"https://googleapis.com{API_KEY_TEKS}"
        res = requests.post(
            url,
            headers={"Content-Type": "application/json"},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=30
        )
        data = res.json()
        if "candidates" in data:
            return data["candidates"][0]["content"]["parts"][0]["text"]
        return f"Error Gemini: {data}"
    except Exception as e:
        return f"Gagal terhubung ke AI: {str(e)}"
