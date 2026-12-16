import os, json, subprocess, requests, urllib.parse
from konfigurasi import API_KEY_GAMBAR, API_KEY_SUARA

def buat_gambar_terkunci(prompt, ref_wajah, seed, output_path):
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        prompt_url = urllib.parse.quote(prompt)
        base_img = "https://" + "image.pollinations.ai/prompt/"
        url = f"{base_img}{prompt_url}?seed={seed}&width=720&height=1280&nologo=true"
        res = requests.get(url, timeout=60)
        if res.status_code == 200:
            with open(output_path, "wb") as f:
                f.write(res.content)
    except Exception as e:
        print("Gagal buat gambar:", e)

def buat_suara_terkunci(teks, voice_id, emosi, output_path):
    if not API_KEY_SUARA or "ISI_API_KEY" in API_KEY_SUARA:
        return
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        vid = voice_id if voice_id and voice_id != "default" else "21m00Tcm4TlvDq8ikWAM"
        base_tts = "https://" + "api.elevenlabs.io/v1/text-to-speech/"
        url = f"{base_tts}{vid}"
        headers = {
            "xi-api-key": API_KEY_SUARA,
            "Content-Type": "application/json"
        }
        data = {
            "text": teks,
            "model_id": "eleven_multilingual_v2"
        }
        res = requests.post(url, json=data, headers=headers, timeout=60)
        if res.status_code == 200:
            with open(output_path, "wb") as f:
                f.write(res.content)
    except Exception as e:
        print("Gagal buat suara:", e)

def perbarui_keadaan_dan_render(folder_proyek, data_alur, data_identitas):
    file_keadaan = os.path.join(folder_proyek, "memori", "keadaan.json")
    os.makedirs(os.path.dirname(file_keadaan), exist_ok=True)
    keadaan = {"lokasi": "Kota", "cuaca": "Cerah", "pakaian": "Kemeja putih", "emosi": "Tenang"}
    if os.path.exists(file_keadaan):
        with open(file_keadaan) as f:
            keadaan = json.load(f)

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

    prompt_visual = f"{tokoh['dna_wajah']}, memakai {keadaan['pakaian']}, latar {keadaan['lokasi']}, cuaca {keadaan['cuaca']}, sinematik"

    buat_gambar_terkunci(prompt_visual, tokoh["foto_master"], tokoh["seed_paten"], img_out)
    buat_suara_terkunci(data_alur["teks_aktif"], tokoh["voice_id_permanen"], keadaan["emosi"], aud_out)

    return {
        "prompt_visual": prompt_visual,
        "keadaan": keadaan,
        "file_gambar": img_out if os.path.exists(img_out) else "Gagal unduh gambar",
        "file_suara": aud_out if os.path.exists(aud_out) else "Suara belum aktif/API kosong"
    }
