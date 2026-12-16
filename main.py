import os, sqlite3, json
import flet as ft

from sistem1_katalog import init_katalog, tambah_novel_otomatis, KATALOG_DB
from sistem2_memori import kelola_alur_dan_sambung
from sistem3_identitas import kunci_identitas_tokoh
from sistem4_keadaan_film import perbarui_keadaan_dan_render

def jalankan_sistem_utama(folder_proyek, teks_baru="", sambung_ai=False):
    hasil_alur = kelola_alur_dan_sambung(folder_proyek, teks_baru, sambung_ai)
    identitas_paten = kunci_identitas_tokoh(folder_proyek)
    hasil_produksi = perbarui_keadaan_dan_render(folder_proyek, hasil_alur, identitas_paten)
    return {
        "status": "Sukses diproses berurutan",
        "ingatan_cerita": hasil_alur["ingatan_utuh"],
        "teks_adegan": hasil_alur["teks_aktif"],
        "visual_dan_suara": hasil_produksi
    }

def main(page: ft.Page):
    page.title = "Studio Novel ke Film AI"
    page.theme_mode = ft.ThemeMode.DARK
    init_katalog()
    sesi = {"folder": None}

    daftar_novel = ft.Column()
    input_cerita = ft.TextField(label="Ketik lanjutan cerita di sini...", multiline=True, min_lines=3)
    gambar_adegan = ft.Image(src="", width=320, height=480, visible=False, border_radius=10)
    log_layar = ft.Text("Pilih novel di tab Rak untuk memulai.", selectable=True, size=12)

    def muat_rak():
        daftar_novel.controls.clear()
        conn = sqlite3.connect(KATALOG_DB)
        for nid, judul, folder in conn.execute("SELECT * FROM novel ORDER BY rowid DESC").fetchall():
            daftar_novel.controls.append(
                ft.ListTile(
                    title=ft.Text(judul, weight="bold"),
                    trailing=ft.Button("Buka", on_click=lambda e, f=folder: buka_proyek(f))
                )
            )
        conn.close()
        page.update()

    def buka_proyek(folder):
        sesi["folder"] = folder
        tabs.selected_index = 1
        eksekusi_utama(False)

    def eksekusi_utama(sambung_ai):
        if not sesi["folder"]:
            log_layar.value = "Pilih atau impor novel dulu di Tab 1!"
            page.update()
            return
        log_layar.value = "Sedang memproses cerita, visual & suara dengan AI..."
        page.update()

        output = jalankan_sistem_utama(sesi["folder"], input_cerita.value, sambung_ai)
        input_cerita.value = ""

        path_img = output.get("visual_dan_suara", {}).get("file_gambar", "")
        if path_img and os.path.exists(path_img):
            gambar_adegan.src = path_img
            gambar_adegan.visible = True
        else:
            gambar_adegan.visible = False

        log_layar.value = json.dumps(output, indent=2, ensure_ascii=False)
        page.update()

    picker = ft.FilePicker()

    async def impor_file(e):
        files = await picker.pick_files(allow_multiple=True, allowed_extensions=["txt"])
        if files:
            for f in files:
                with open(f.path, "r", encoding="utf-8", errors="ignore") as fp:
                    tambah_novel_otomatis(f.name, fp.read())
            muat_rak()

    tabs = ft.Tabs(
        selected_index=0,
        length=2,
        expand=True,
        content=ft.Column(
            expand=True,
            controls=[
                ft.TabBar(
                    tabs=[
                        ft.Tab(label="1. Rak Multi-Novel"),
                        ft.Tab(label="2. Sistem Utama Pembuat Film"),
                    ]
                ),
                ft.TabBarView(
                    expand=True,
                    controls=[
                        ft.Column(
                            scroll=ft.ScrollMode.AUTO,
                            controls=[
                                ft.Button("+ Impor Banyak Novel (.txt)", on_click=impor_file),
                                daftar_novel,
                            ],
                        ),
                        ft.Column(
                            scroll=ft.ScrollMode.AUTO,
                            controls=[
                                input_cerita,
                                ft.Row([
                                    ft.Button("Proses Teks Baru", on_click=lambda _: eksekusi_utama(False)),
                                    ft.Button("AI Sambung Cerita", on_click=lambda _: eksekusi_utama(True)),
                                ]),
                                gambar_adegan,
                                log_layar,
                            ],
                        ),
                    ],
                ),
            ],
        ),
    )

    page.add(tabs)
    muat_rak()

ft.run(main)
