"""Assemble the folder "Siap Submit JAIC". Usage: jaic_paket.py <scratch> <project_dir>"""
import sys, os, shutil, glob, re
import docx
from docx.oxml.ns import qn

S, W = sys.argv[1:3]
JM = f"{W}/Siap Submit JMSK"
D = f"{W}/Siap Submit JAIC"
NAME = "Naskah_JAIC_WaySekampung_Kelompok6.docx"
for sub in ("01_Naskah", "02_Gambar", "03_Kode_dan_Data", "04_Metadata_OJS", "05_Internal_JANGAN_DIUNGGAH/skrip"):
    os.makedirs(f"{D}/{sub}", exist_ok=True)

# remove the two temporary files this session created for the layout check
old = f"{D}/01_Naskah/Naskah_JAIC_Kelompok6.docx"
if os.path.exists(old):
    os.remove(old)
shutil.rmtree(f"{D}/05_Internal_JANGAN_DIUNGGAH/cek_tampilan", ignore_errors=True)

shutil.copy(f"{S}/jaic/Naskah_JAIC.docx", f"{D}/01_Naskah/{NAME}")
for f in sorted(glob.glob(f"{S}/jaic/fig/*.png")):
    shutil.copy(f, f"{D}/02_Gambar/")
K = f"{JM}/03_Kode_dan_Data"
for f in ("Olah_Data_Final_DM.ipynb", "Olah_Data_Final_DM_Colab.ipynb", "requirements.txt"):
    shutil.copy(f"{K}/{f}", f"{D}/03_Kode_dan_Data/")
for sub in ("data_raw", "output"):
    shutil.copytree(f"{K}/{sub}", f"{D}/03_Kode_dan_Data/{sub}", dirs_exist_ok=True)
shutil.copy(f"{S}/scripts/jaic_gambar.py", f"{D}/03_Kode_dan_Data/buat_gambar_jaic.py")
for f in ("jaic_bangun.py", "jaic_gambar.py", "jaic_audit.py", "jaic_paket.py"):
    shutil.copy(f"{S}/scripts/{f}", f"{D}/05_Internal_JANGAN_DIUNGGAH/skrip/")
shutil.copy(f"{S}/jaic/template.docx", f"{D}/05_Internal_JANGAN_DIUNGGAH/skrip/JAIC_Template_2027.docx")

open(f"{D}/03_Kode_dan_Data/README.md", "w").write("""# Code and data

- `Olah_Data_Final_DM.ipynb`: executed notebook (Python 3.12, macOS arm64; packages in `requirements.txt`). Input data are in `data_raw/`.
- `Olah_Data_Final_DM_Colab.ipynb`: ready-to-run copy for Google Colab (downloads the data, checks them against the reference sums, writes `hasil_colab.zip`).
- `buat_gambar_jaic.py`: makes Figures 1-6 of the manuscript: `python buat_gambar_jaic.py data_raw output <figure_dir>`.

| File in `output/` | Content | In the manuscript |
|---|---|---|
| tabel1_deskriptif.csv | descriptive statistics | Table 1 |
| tabel2_split.csv | data split | Table 3 |
| tabel3_kinerja.csv | model performance | Table 4 |
| tabel_kepekaan_seed.csv, kepekaan_seed_ringkasan.json | 30 values of random_state | Table 5 |
| tabel4_per_kelas.csv | per-class performance, XGBoost | Table 6 |
| matriks_konfusi_*.csv | test confusion matrices | Figure 5 |
| permutation_importance.csv | feature importance | Figure 6 |

Feature names in the manuscript are translated from the code: hulu = upstream, tengah = middle, hilir = downstream.
Random Forest and XGBoost results can differ slightly between computing environments.
""")

# ---------------- OJS metadata taken from the manuscript itself
d = docx.Document(f"{D}/01_Naskah/{NAME}")
body = d.element.body
txt = lambda p: "".join(t.text or "" for t in p.iter(qn("w:t")))
info = body.findall(qn("w:tbl"))[0]
cell = lambda r, c: info.findall(qn("w:tr"))[r].findall(qn("w:tc"))[c]
abstract = txt(cell(1, 2).findall(qn("w:p"))[0])
keywords = [txt(p) for p in cell(2, 0).findall(qn("w:p"))[1:] if txt(p).strip()]
paras = [txt(p).replace("\t", " ") for p in body.findall(qn("w:p"))]
i = paras.index("REFERENCES")
refs = []
for p in body.findall(qn("w:p"))[i + 1:]:
    s = "".join((e.text or "") if e.tag == qn("w:t") else (" " if e.tag == qn("w:tab") and e.getparent().tag == qn("w:r") else "") for e in p.iter())
    if s.startswith("["):
        refs.append(s)
title = d.core_properties.title
meta = f"""# Metadata untuk formulir OJS JAIC

Disalin dari naskah. Perbarui lagi setelah angka diganti dengan hasil Colab.

## Title
{title}

## Authors (urut)
| No | Nama | Email | Afiliasi | Korespondensi |
|---|---|---|---|---|
| 1 | Afifah Fauziah | afifah.123450002@student.itera.ac.id | Data Science Study Program, Faculty of Science, Institut Teknologi Sumatera | |
| 2 | Nadia Faraj Alyafaatin Simbolon | nadia.123450092@student.itera.ac.id | sama | |
| 3 | M. Syamsuddin Wisnubroto | syamsuddin.wisnubroto@sd.itera.ac.id | sama | Ya |
| 4 | Indah Suciati | indah.suciati@sd.itera.ac.id | sama | |

Negara: Indonesia. Bahasa naskah: English.

## Abstract
{abstract}

## Keywords
{"; ".join(keywords)}

## References
""" + "\n\n".join(refs) + "\n"
open(f"{D}/04_Metadata_OJS/Metadata_JAIC.md", "w").write(meta)

open(f"{D}/BACA_DULU.md", "w").write(f"""# Paket submit JAIC - Kelompok 6

Jurnal: Journal of Applied Informatics and Computing (JAIC), Politeknik Negeri Batam. Naskah berbahasa Inggris, 11 halaman.

**Belum boleh dikirim.** Angka Random Forest dan XGBoost di naskah ini masih dari komputer Mac, belum dari Google Colab,
dan bagian bertanda kuning belum dikonfirmasi penulis. Lihat `05_Internal_JANGAN_DIUNGGAH/CATATAN_JAIC.md`.

| Folder | Isi | Unggah ke OJS? |
|---|---|---|
| 01_Naskah | `{NAME}` (template JAIC) | Ya |
| 02_Gambar | Gambar 1-6 resolusi penuh | Hanya bila diminta editor |
| 03_Kode_dan_Data | Notebook, data, keluaran, skrip gambar | Opsional (suplemen) |
| 04_Metadata_OJS | Judul, penulis, abstrak, kata kunci, pustaka | Disalin ke formulir |
| 05_Internal_JANGAN_DIUNGGAH | Catatan dan skrip penyusun | Tidak |
""")

open(f"{D}/05_Internal_JANGAN_DIUNGGAH/CATATAN_JAIC.md", "w").write("""# Catatan penyusunan versi JAIC (3 Desember 2026)

## A. Yang harus diselesaikan sebelum submit
1. **Angka dari Colab.** Jalankan `03_Kode_dan_Data/Olah_Data_Final_DM_Colab.ipynb` di Colab, taruh `hasil_colab.zip` di folder Kelompok 6.
   Angka, gambar, dan kalimat lingkungan komputasi (Subbab 2.6) lalu diganti. Bila hasil Colab bertentangan dengan
   kalimat di naskah (misalnya model terpilih berubah), skrip penyusun berhenti dan mencantumkan klaim yang harus ditulis ulang.
2. **CRediT.** Tabel peran penulis masih kosong (nama ditandai kuning). Isi peran tiap penulis; tiap penulis minimal satu dari
   C/M/Fo/I dan satu dari O/E.
3. **Funding** (kuning): "Authors state no funding involved." Konfirmasi atau ganti.
4. **Ketersediaan kode** (kuning): "available from the corresponding author upon reasonable request." Konfirmasi atau ganti
   dengan tautan repositori.
5. Hapus semua sorotan kuning setelah butir 2-4 selesai.
6. **Alamat korespondensi** (Jalan Terusan Ryacudu, Way Hui, Jati Agung, Lampung Selatan 35365) diambil dari hasil pencarian web; cek.
7. **Similarity** (iThenticate/Turnitin) di bawah 20% dan paling banyak 3% per sumber.
8. Persetujuan keempat penulis. APC Rp500.000 bila diterima (periksa lagi di situs jurnal).
9. Pustaka [15] (Syaputra dkk.) tanpa DOI dan teks lengkapnya belum saya baca; cek klaim SMOTE/SMOTEENN dan deteksi kelas minoritas.
10. Pustaka [14] dan [15] adalah sitasi diri (M. S. Wisnubroto sebagai salah satu penulis).
11. Batas kelas 5 dan 20 mm/hari ditulis sebagai pilihan penulis. Bila ada sumber resmi, tambahkan.

## B. Perbedaan dari versi JMSK
- Bahasa Inggris; susunan mengikuti template JAIC (INTRODUCTION, METHOD, RESULT AND DISCUSSION, CONCLUSION, pernyataan wajib).
- Judul menjadi "Next-Day Rainfall Intensity Classification in the Way Sekampung Watershed" (9 kata, tanpa nama metode,
  sesuai petunjuk template).
- Abstrak 178 kata, 6 kata kunci.
- Tabel nilai identik antartitik diringkas ke teks Subbab 2.2; tabel pembagian data dan proporsi kelas digabung (Table 3);
  daftar fitur menjadi Table 2; tiga matriks konfusi digabung menjadi Figure 5.
- Semua gambar dibuat ulang berlabel Inggris; diagram alir disusun ulang.
- Sitasi gaya IEEE, 18 pustaka (15 artikel jurnal). Pustaka tambahan: MERRA-2 (Gelaro dkk.), He & Garcia, SMOTE (Chawla dkk.),
  Sokolova & Lapalme, scikit-learn (Pedregosa dkk.). DOI empat yang pertama dicek di Crossref.
- Pernyataan bahwa meteorologi NASA POWER bersumber dari MERRA-2 sesuai keterangan "sources" pada API NASA POWER.
- Acknowledgements memakai kalimat rujukan dari https://power.larc.nasa.gov/docs/referencing/ . NASA POWER juga meminta
  tautan publikasi dikirim ke alamat yang tercantum di halaman itu setelah artikel terbit.

## C. Bagian yang diisi jurnal
Riwayat artikel (Received/Revised/Accepted), volume, nomor, halaman, dan DOI pada kepala/kaki halaman dibiarkan seperti template.

## D. Pemeriksaan yang sudah dilakukan
- Audit otomatis (`skrip/jaic_audit.py`): ukuran halaman, margin dan gaya sama dengan template; judul, abstrak, kata kunci dalam batas;
  Tabel 1-6, Gambar 1-6, Persamaan (1)-(2) dirujuk berurutan; sitasi [1]-[18] berurutan menurut kemunculan; angka cocok dengan keluaran notebook.
- Tampilan dilihat di Microsoft Word: 11 halaman. Halaman pertama dan terakhir versi final juga sudah dilihat;
  halaman tengah dilihat pada versi sebelumnya yang teksnya sama.

## E. Membangun ulang naskah
    python buat_gambar_jaic.py <data_raw> <output> <fig>
    python jaic_bangun.py JAIC_Template_2027.docx <folder_hasil> <fig> <naskah_JMSK.docx> <keluaran.docx>
    python jaic_audit.py <keluaran.docx> JAIC_Template_2027.docx <folder_hasil>
`<folder_hasil>` berisi `data_raw/`, `output/`, dan `hasil.json`. Persamaan disalin dari naskah JMSK di `../Siap Submit JMSK/01_Naskah/`.
""")

# pointer from the older package
p = f"{JM}/BACA_DULU.md"
s = open(p).read()
if "Siap Submit JAIC" not in s:
    s = s.replace("\n", "\n\n**Versi yang dipakai sekarang: `../Siap Submit JAIC/`.** Folder ini disimpan sebagai arsip versi JMSK dan sumber notebook.\n", 1)
    open(p, "w").write(s)
print("refs:", len(refs), "| keywords:", keywords)
