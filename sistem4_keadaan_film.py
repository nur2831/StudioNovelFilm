import os, json, subprocess, requests
from konfigurasi import API_KEY_GAMBAR, API_KEY_SUARA

def perbarui_keadaan_dan_render(folder_proyek, data_alur, data_identitas):
    file_keadaan = os.path.join(folder_proyek, "memori", "keadaan.json")
    keadaan = {"lokasi": "Kota", "cuaca": "Cerah", "pakaian": "Kemeja putih", "emosi": "Tenang"}
    if os.path.exists(file_keadaan):
        with open(file_keadaan) as f:
            keadaan = json.load(f)

    # Sensor perubahan keadaan sesuai isi cerita terbaru
    teks_low = data_alur["teks_aktif"].lower()
    if "hujan" in teks_low or "badai" in teks_low:
        keadaan.update({"cuaca": "Hujan Badai Malam", "pakaian": "Jaket basah kuyup", "emosi": "Teriak tegang"})
    elif "luka" in teks_low or "darah" in teks_low:
        keadaan.update({"pakaian": "Baju robek berdarah", "emosi": "Terengah kesakitan"})

    with open(file_keadaan, "w") as f:
        json.dump(keadaan, f, indent=2)

    tokoh = data_identitas["Tokoh_Utama"]
    no = data_alur["nomor_adegan"]
    img_out = os.path.join(folder_proyek, "aset_adegan", f"adegan_{no:03d}.png")
    aud_out = os.path.join(folder_proyek, "aset_adegan", f"suara_{no:03d}.mp3")
    vid_out = os.path.join(folder_proyek, "aset_adegan", f"klip_{no:03d}.mp4")

    # Rakit perintah final gabungan Sistem 2, 3, & 4
    prompt_visual = f"{tokoh['dna_wajah']}, memakai {keadaan['pakaian']}, latar {keadaan['lokasi']}, cuaca {keadaan['cuaca']}, sinematik"
    
    # Render gambar & suara (memakai fungsi API masing-masing)
    buat_gambar_terkunci(prompt_visual, tokoh["foto_master"], tokoh["seed_paten"], img_out)
    buat_suara_terkunci(data_alur["teks_aktif"], tokoh["voice_id_permanen"], keadaan["emosi"], aud_out)

    # Gabungkan gambar + suara menjadi klip video adegan menggunakan FFmpeg
    if os.path.exists(img_out) and os.path.exists(aud_out):
        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-i", img_out, "-i", aud_out,
            "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac",
            "-pix_fmt", "yuv420p", "-shortest", vid_out
        ], check=True)

    return {"prompt_visual": prompt_visual, "keadaan": keadaan, "file_klip": vid_out}

def buat_gambar_terkunci(prompt, ref_wajah, seed, output_path):
    # Hubungkan ke API Image Generator yang mendukung IP-Adapter / FaceID
    pass

def buat_suara_terkunci(teks, voice_id, emosi, output_path):
    # Hubungkan ke API Text-to-Speech / Voice Cloning
    pass
