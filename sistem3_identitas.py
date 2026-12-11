import os, json

def kunci_identitas_tokoh(folder_proyek):
    file_master = os.path.join(folder_proyek, "memori", "identitas_master.json")
    if not os.path.exists(file_master):
        data_paten = {
            "Tokoh_Utama": {
                "dna_wajah": "Pria Indonesia usia 22 tahun, rahang tegas, mata cokelat gelap, rambut hitam ikal pendek",
                "foto_master": os.path.join(folder_proyek, "wajah", "master_wajah.png"),
                "seed_paten": 847291,
                "voice_id_permanen": "voice_pria_tegas_01",
                "sampel_suara_master": os.path.join(folder_proyek, "suara", "master_suara.wav")
            }
        }
        with open(file_master, "w") as f:
            json.dump(data_paten, f, indent=2)
    with open(file_master) as f:
        return json.load(f)
