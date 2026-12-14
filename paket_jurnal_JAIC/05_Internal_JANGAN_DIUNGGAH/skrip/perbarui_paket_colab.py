"""Switch the folder "Siap Submit JAIC" to the Google Colab results. Run once.
Usage: perbarui_paket_colab.py <scratch> <project_dir>"""
import sys, os, shutil, glob, json
import docx
from docx.oxml.ns import qn

N, W = sys.argv[1:3]
D = f"{W}/Siap Submit JAIC"
I = f"{D}/05_Internal_JANGAN_DIUNGGAH"
A = f"{I}/arsip_versi_mac"
K = f"{D}/03_Kode_dan_Data"
NAME = "Naskah_JAIC_WaySekampung_Kelompok6.docx"
assert not os.path.exists(A), "sudah pernah dijalankan"
for sub in ("gambar", "skrip"):
    os.makedirs(f"{A}/{sub}")

# 1. keep the Mac version as an archive
shutil.move(f"{D}/01_Naskah/{NAME}", f"{A}/Naskah_JAIC_angka_Mac.docx")
for f in glob.glob(f"{D}/02_Gambar/*.png"):
    shutil.move(f, f"{A}/gambar/")
shutil.move(f"{K}/output", f"{A}/output_mac")
shutil.move(f"{K}/Olah_Data_Final_DM.ipynb", f"{A}/Olah_Data_Final_DM_Mac.ipynb")
shutil.copy(f"{K}/requirements.txt", f"{A}/requirements_mac.txt")
shutil.move(f"{I}/skrip/jaic_paket.py", f"{A}/skrip/jaic_paket.py")

# 2. Colab version
shutil.copy(f"{N}/kerja/Naskah_JAIC_colab.docx", f"{D}/01_Naskah/{NAME}")
for f in glob.glob(f"{N}/fig_colab/*.png"):
    shutil.copy(f, f"{D}/02_Gambar/")
shutil.copytree(f"{N}/run_colab/output", f"{K}/output")
for f in ("jaic_bangun.py", "jaic_gambar.py", "jaic_audit.py", "dump.py", "perbarui_paket_colab.py"):
    shutil.copy(f"{N}/skrip/{f}", f"{I}/skrip/")
shutil.copy(f"{N}/skrip/jaic_gambar.py", f"{K}/buat_gambar_jaic.py")

# 3. executed Colab notebook: keep the raw save internally, publish a copy without account details
nbp = f"{K}/Olah_Data_Final_DM_Colab.ipynb"
shutil.copy(nbp, f"{I}/Olah_Data_Final_DM_Colab_simpanan_asli.ipynb")
nb = json.load(open(nbp))
for c in nb["cells"]:
    md = c.get("metadata", {})
    for key in ("executionInfo", "outputId", "colab"):
        md.pop(key, None)
nb["metadata"].get("colab", {}).pop("provenance", None)
old = ("Data masukan tersedia di folder `data_raw/` sehingga sel unduh memakai berkas tersebut. Angka pada naskah diperoleh dengan Python 3.12 pada macOS (arm64), scikit-learn 1.6.1, dan XGBoost 3.4.1; di lingkungan lain angka Random Forest dan XGBoost dapat sedikit berbeda. Gambar 3.1-3.5 pada naskah dirender ulang dengan `buat_gambar.py` (label berbahasa Indonesia).")
new = ("Angka pada naskah diperoleh dari Google Colab (dijalankan 3 Desember 2026; Python 3.13.18 pada Linux x86_64, scikit-learn 1.6.1, XGBoost 3.4.1), dengan data yang diunduh dari NASA POWER saat dijalankan. Di lingkungan lain angka Random Forest dan XGBoost dapat sedikit berbeda. Penomoran tabel dan gambar pada notebook mengikuti naskah versi sebelumnya; padanannya pada naskah JAIC ada di `README.md`. Gambar pada naskah dibuat ulang dengan `buat_gambar_jaic.py`.")
src = "".join(nb["cells"][0]["source"])
assert src.count(old) == 1
nb["cells"][0]["source"] = src.replace(old, new).splitlines(keepends=True)
json.dump(nb, open(nbp, "w"), indent=1, ensure_ascii=False)
blob = open(nbp).read()
assert "userId" not in blob and "displayName" not in blob

open(f"{K}/requirements.txt", "w").write("# Google Colab, Python 3.13.18 (3 December 2026)\nnumpy==2.4.6\npandas==2.2.3\nscikit-learn==1.6.1\nscipy==1.16.3\nxgboost==3.4.1\nmatplotlib\nseaborn\njoblib\nrequests\n")
open(f"{K}/README.md", "w").write("""# Code and data

- `Olah_Data_Final_DM_Colab.ipynb`: notebook executed on Google Colab on 3 December 2026 (Python 3.13.18, Linux x86_64).
  All numbers in the manuscript come from this run. Package versions are in `requirements.txt`.
- `data_raw/`: NASA POWER data; the Colab download matched these files (row counts and column sums).
- `output/`: results of the Colab run.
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
| hasil.json | all results used to build the manuscript | |

Feature names in the manuscript are translated from the code: hulu = upstream, tengah = middle, hilir = downstream.
Random Forest and XGBoost results can differ slightly between computing environments.
""")

# 4. OJS metadata from the new manuscript
d = docx.Document(f"{D}/01_Naskah/{NAME}")
body = d.element.body
txt = lambda p: "".join(t.text or "" for t in p.iter(qn("w:t")))
info = body.findall(qn("w:tbl"))[0]
cell = lambda r, c: info.findall(qn("w:tr"))[r].findall(qn("w:tc"))[c]
abstract = txt(cell(1, 2).findall(qn("w:p"))[0])
keywords = [txt(p) for p in cell(2, 0).findall(qn("w:p"))[1:] if txt(p).strip()]
ps = body.findall(qn("w:p"))
start = next(i for i, p in enumerate(ps) if txt(p) == "REFERENCES")
refs = []
for p in ps[start + 1:]:
    s = "".join((e.text or "") if e.tag == qn("w:t") else (" " if e.tag == qn("w:tab") and e.getparent().tag == qn("w:r") else "") for e in p.iter())
    if s.startswith("["):
        refs.append(s)
mp = f"{D}/04_Metadata_OJS/Metadata_JAIC.md"
s = open(mp).read()
head = s[:s.index("## Abstract")].replace("Disalin dari naskah. Perbarui lagi setelah angka diganti dengan hasil Colab.", "Disalin dari naskah dengan angka Google Colab (3 Desember 2026).")
open(mp, "w").write(head + f"## Abstract\n{abstract}\n\n## Keywords\n{'; '.join(keywords)}\n\n## References\n" + "\n\n".join(refs) + "\n")
assert len(refs) == 18 and "0.386" in abstract

open(f"{D}/BACA_DULU.md", "w").write(f"""# Paket submit JAIC - Kelompok 6

Jurnal: Journal of Applied Informatics and Computing (JAIC), Politeknik Negeri Batam. Naskah berbahasa Inggris.
Angka dan gambar berasal dari Google Colab (dijalankan 3 Desember 2026).

**Belum boleh dikirim** sebelum bagian bertanda kuning diisi. Lihat `05_Internal_JANGAN_DIUNGGAH/CATATAN_JAIC.md`.

| Folder | Isi | Unggah ke OJS? |
|---|---|---|
| 01_Naskah | `{NAME}` (template JAIC) | Ya |
| 02_Gambar | Gambar 1-6 resolusi penuh | Hanya bila diminta editor |
| 03_Kode_dan_Data | Notebook Colab, data, keluaran, skrip gambar | Opsional (suplemen) |
| 04_Metadata_OJS | Judul, penulis, abstrak, kata kunci, pustaka | Disalin ke formulir |
| 05_Internal_JANGAN_DIUNGGAH | Catatan, skrip, arsip versi angka Mac | Tidak |
""")

cp = f"{I}/CATATAN_JAIC.md"
s = open(cp).read()
a = s.index("## A. Yang harus diselesaikan sebelum submit")
b = s.index("2. **CRediT.**")
s = s[:a] + "## A. Yang harus diselesaikan sebelum submit\n" + s[b:]
for i in range(2, 12):
    s = s.replace(f"\n{i}. ", f"\n{i - 1}. ", 1)
s = s.replace("Hapus semua sorotan kuning setelah butir 2-4 selesai.", "Hapus semua sorotan kuning setelah butir 1-3 selesai.")
a = s.index("## D. Pemeriksaan yang sudah dilakukan")
s = s[:a] + """## D. Angka Google Colab (3 Desember 2026)
- Notebook dijalankan per sel di Google Colab lewat browser bawaan aplikasi; semua 22 sel kode selesai tanpa galat.
  Data NASA POWER yang diunduh Colab sama dengan `data_raw/` (SAMA untuk tiga titik).
- Lingkungan: Python 3.13.18, Linux x86_64, scikit-learn 1.6.1, XGBoost 3.4.1. Berkas unduhan: `../../Hasil Colab/hasil_colab.zip`.
- Dibanding versi Mac: SVM, data, dan pembagian data sama; angka RF dan XGBoost berubah sedikit.
  Kalimat yang ditulis ulang: XGBoost kini unggul 0,017 atas RF pada validasi (bukan 0,001); XGBoost sedikit di ATAS
  baseline persistensi pada macro-F1 tetapi di bawahnya pada akurasi; XGBoost melampaui RF pada validasi di 15 dari 30 seed
  dan melampaui persistensi di 13 dari 30; seluruh pembahasan kepentingan fitur (hanya 5 dari 24 fitur bernilai positif;
  Figure 6 kini menampilkan 24 fitur).
- Urutan kepentingan fitur berbeda jauh antara Mac dan Colab. Naskah sudah menyatakan urutan itu tidak dapat diandalkan.
- Dugaan bahwa nilai negatif besar pada tmin_mean berkaitan dengan perubahan antarperiode tidak diuji di naskah.
  (Cek cepat dari data_raw: rata-rata suhu minimum 24,35 °C pada 2015-2022 dan 24,77 °C pada 2024-2025.)

## E. Pemeriksaan yang sudah dilakukan
- Audit otomatis (`skrip/jaic_audit.py`): 0 masalah.

## F. Berbagi berkas di Google Drive
Notebook (dan kemungkinan folder proyek) dapat **diedit oleh siapa pun di domain itera.ac.id yang punya tautan**.
Karena itu Colab menonaktifkan "Run all". Sebelum dijalankan, isi kode dicocokkan dengan salinan asli dan sama.
Pertimbangkan membatasi akses di pengaturan berbagi Drive.

## G. Membangun ulang naskah
    python buat_gambar_jaic.py <data_raw> <output> <fig>
    python jaic_bangun.py JAIC_Template_2027.docx <folder_hasil> <fig> <naskah_JMSK.docx> <keluaran.docx>
    python jaic_audit.py <keluaran.docx> JAIC_Template_2027.docx <folder_hasil>
`<folder_hasil>` berisi `data_raw/` dan `output/` (dengan `hasil.json`), misalnya `03_Kode_dan_Data/`.
Persamaan disalin dari naskah JMSK di `../Siap Submit JMSK/01_Naskah/`.
"""
open(cp, "w").write(s)
print("paket diperbarui | refs:", len(refs))
