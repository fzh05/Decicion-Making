"""Replace the (unedited) _final manuscripts with the build that includes the optional fixes."""
import sys, os, shutil, filecmp
import docx
from docx.oxml.ns import qn
N, D = sys.argv[1:3]
I = f"{D}/05_Internal_JANGAN_DIUNGGAH"
MAIN = "Naskah_JAIC_WaySekampung_Kelompok6_final.docx"
ANON = "Naskah_JAIC_WaySekampung_Kelompok6_final_Anonim.docx"
A = f"{I}/arsip_sebelum_opsional"
os.makedirs(A)
for src, dst in (("naskah.docx", MAIN), ("naskah_anon.docx", ANON)):
    assert filecmp.cmp(f"{N}/kerja/final/{src}", f"{D}/01_Naskah/{dst}", shallow=False), dst + " sudah disunting"
    shutil.copy(f"{D}/01_Naskah/{dst}", f"{A}/{dst}")
    shutil.copy(f"{N}/kerja/final2/{src}", f"{D}/01_Naskah/{dst}")
for f in ("jaic_bangun.py", "paket_opsional.py"):
    shutil.copy(f"{N}/skrip/{f}", f"{I}/skrip/{f}")

d = docx.Document(f"{D}/01_Naskah/{MAIN}"); body = d.element.body
txt = lambda p: "".join(t.text or "" for t in p.iter(qn("w:t")))
cell = body.findall(qn("w:tbl"))[0].findall(qn("w:tr"))[2].findall(qn("w:tc"))[0]
kw = [txt(p) for p in cell.findall(qn("w:p"))[1:] if txt(p).strip()]
assert "Persistence Baseline" in kw
mp = f"{D}/04_Metadata_OJS/Metadata_JAIC.md"; m = open(mp).read()
m = m[:m.index("## Keywords")] + "## Keywords\n" + "; ".join(kw) + "\n\n" + m[m.index("## References"):]
open(mp, "w").write(m)

cp = f"{I}/CATATAN_JAIC.md"; s = open(cp).read()
a = s.index("versi anonim hanya memuat nama pada pustaka [14]-[15]; metadata, RIS, dan notebook anonim cocok. Temuan (BELUM diperbaiki):")
b = s.index("Tampilan dan jumlah halaman \"_final\" di Word masih belum diperiksa")
s = s[:a] + """versi anonim hanya memuat nama pada pustaka [14]-[15]; metadata, RIS, dan notebook anonim cocok.
DITERAPKAN 4 Desember 2026 pada berkas "_final" (versi sebelumnya di `arsip_sebelum_opsional/`):
- Subbab 3.1: musim hujan "November-April".
- Kata kunci "Rainfall Classification" diganti "Persistence Baseline".
- Subbab 2.6: SVM memakai nilai bawaan scikit-learn C = 1 dan gamma = scale.
""" + s[b:]
open(cp, "w").write(s)
print("paket diperbarui | kata kunci:", kw)
