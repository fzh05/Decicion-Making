"""Put the corrected manuscripts into "Siap Submit JAIC" and update metadata and notes."""
import sys, os, shutil, re
import docx
from docx.oxml.ns import qn
N, D = sys.argv[1:3]
I = f"{D}/05_Internal_JANGAN_DIUNGGAH"
OLD = ["Naskah_JAIC_WaySekampung_Kelompok6.docx", "Naskah_JAIC_WaySekampung_Kelompok6_Anonim.docx"]
MAIN = "Naskah_JAIC_WaySekampung_Kelompok6_final.docx"
ANON = "Naskah_JAIC_WaySekampung_Kelompok6_final_Anonim.docx"
A = f"{I}/arsip_sebelum_cek"
os.makedirs(A)
for f in OLD:                       # new names, so a Word window still holding the old file cannot overwrite the fix
    shutil.move(f"{D}/01_Naskah/{f}", f"{A}/{f}")
shutil.copy(f"{N}/kerja/final/naskah.docx", f"{D}/01_Naskah/{MAIN}")
shutil.copy(f"{N}/kerja/final/naskah_anon.docx", f"{D}/01_Naskah/{ANON}")
os.system(f'"{sys.executable}" -I "{N}/skrip/buat_ris.py" "{D}/04_Metadata_OJS/Referensi_JAIC.ris" >/dev/null')
assert "10.52005/vj4thk71" in open(f"{D}/04_Metadata_OJS/Referensi_JAIC.ris").read()
for f in ("jaic_bangun.py", "buat_ris.py", "verif_mandiri.py", "paket_final.py"):
    shutil.copy(f"{N}/skrip/{f}", f"{I}/skrip/{f}")

d = docx.Document(f"{D}/01_Naskah/{MAIN}"); body = d.element.body
txt = lambda p: "".join(t.text or "" for t in p.iter(qn("w:t")))
ab = txt(body.findall(qn("w:tbl"))[0].findall(qn("w:tr"))[1].findall(qn("w:tc"))[2].findall(qn("w:p"))[0])
ps = body.findall(qn("w:p")); i = next(k for k, p in enumerate(ps) if txt(p) == "REFERENCES")
refs = []
for p in ps[i + 1:]:
    s = "".join((e.text or "") if e.tag == qn("w:t") else (" " if e.tag == qn("w:tab") and e.getparent().tag == qn("w:r") else "") for e in p.iter())
    if s.startswith("["):
        refs.append(s)
mp = f"{D}/04_Metadata_OJS/Metadata_JAIC.md"; m = open(mp).read()
m = m[:m.index("## Abstract")] + f"## Abstract\n{ab}\n\n" + m[m.index("## Keywords"):m.index("## References")] + "## References\n" + "\n\n".join(refs) + "\n"
open(mp, "w").write(m)
assert len(refs) == 18 and "Extreme Gradient Boosting" in m and "vj4thk71" in m

def edit(p, old, new):
    s = open(p).read(); assert s.count(old) == 1, (p, old[:60]); open(p, "w").write(s.replace(old, new))

b = f"{D}/BACA_DULU.md"
edit(b, "| 01_Naskah | `Naskah_JAIC_WaySekampung_Kelompok6.docx` dan versi anonim `Naskah_JAIC_WaySekampung_Kelompok6_Anonim.docx` | Ya (telaah double-anonymous) |",
     f"| 01_Naskah | `{MAIN}` dan versi anonim `{ANON}` | Ya (telaah double-anonymous) |")
edit(b, "| 03_Kode_dan_Data | Notebook Colab, data, keluaran, skrip gambar | Opsional (suplemen) |",
     "| 03_Kode_dan_Data | Notebook Colab, data, keluaran, skrip gambar | Opsional. Selama telaah, pakai `..._anonim.ipynb`; notebook yang satunya memuat nama penulis |")
edit(f"{D}/03_Kode_dan_Data/README.md", "- `data_raw/`:",
     "- `Olah_Data_Final_DM_Colab_anonim.ipynb`: the same executed notebook without author names, for double-anonymous review.\n- `data_raw/`:")

cp = f"{I}/CATATAN_JAIC.md"; s = open(cp).read()
edit(cp, "6. Pustaka [15] (Syaputra dkk.) tanpa DOI dan teks lengkapnya belum saya baca; cek klaim SMOTE/SMOTEENN.",
     "6. Pustaka [15] (Syaputra dkk.): DOI sudah ditambahkan dan klaim cocok dengan abstraknya; teks lengkapnya belum dibaca\n   (laman jurnal menolak akses otomatis).")
s = open(cp).read()
a = s.index("Saran perbaikan (BELUM diterapkan):"); z = s.index("Pustaka [3]: laman jurnal")
s = s[:a] + f"""Perbaikan yang DITERAPKAN (berkas `{MAIN}` dan `{ANON}`; versi sebelumnya di `arsip_sebelum_cek/`):
1. Abstrak memanjangkan XGBoost dan POWER (192 kata).
2. "API" kini hanya untuk Antecedent Precipitation Index.
3. Pustaka [15] diberi DOI 10.52005/vj4thk71; Kesimpulan menulis "SMOTE-based resampling".
4. Subbab 2.5 hanya mengutip [1] untuk pembagian kronologis.
5. Dibuat `03_Kode_dan_Data/Olah_Data_Final_DM_Colab_anonim.ipynb` tanpa nama penulis.
Opsional, belum diterapkan: menulis C = 1 dan gamma = scale (bawaan) untuk SVM.
""" + s[z:]
open(cp, "w").write(s)
print("paket diperbarui")
