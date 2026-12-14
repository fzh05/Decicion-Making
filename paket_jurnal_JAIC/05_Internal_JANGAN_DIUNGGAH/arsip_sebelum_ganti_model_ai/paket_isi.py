"""Put the filled manuscript, anonymous copy and RIS file into "Siap Submit JAIC" and update the notes."""
import sys, os, shutil, glob
N, D = sys.argv[1:3]
I = f"{D}/05_Internal_JANGAN_DIUNGGAH"
MAIN = "Naskah_JAIC_WaySekampung_Kelompok6.docx"
ANON = "Naskah_JAIC_WaySekampung_Kelompok6_Anonim.docx"
assert not glob.glob(f"{D}/01_Naskah/~$*"), "naskah masih terbuka di Word"
A = f"{I}/arsip_sebelum_diisi"
os.makedirs(A)
shutil.move(f"{D}/01_Naskah/{MAIN}", f"{A}/{MAIN}")
shutil.copy(f"{N}/kerja/isi/naskah.docx", f"{D}/01_Naskah/{MAIN}")
shutil.copy(f"{N}/kerja/isi/naskah_anon.docx", f"{D}/01_Naskah/{ANON}")
shutil.copy(f"{N}/kerja/isi/Referensi_JAIC.ris", f"{D}/04_Metadata_OJS/Referensi_JAIC.ris")
for f in ("jaic_bangun.py", "buat_ris.py", "paket_isi.py"):
    shutil.copy(f"{N}/skrip/{f}", f"{I}/skrip/{f}")

def edit(p, old, new):
    s = open(p).read(); assert s.count(old) == 1, (p, old[:60]); open(p, "w").write(s.replace(old, new))

mp = f"{D}/04_Metadata_OJS/Metadata_JAIC.md"
edit(mp, "## Abstract\n", """## Alamat korespondensi
Jl. Terusan Ryacudu, Way Huwi, Jati Agung, Lampung Selatan, Lampung 35365, Indonesia

## Pernyataan (sama dengan naskah)
- Funding: Authors state no funding involved.
- Conflict of interest: Authors state no conflict of interest.
- Data & code availability: data openly available from the NASA POWER Project (https://power.larc.nasa.gov/); code and processed results from the corresponding author upon reasonable request.
- Generative AI: Claude (Claude Sonnet 5.5, Anthropic) was used; see the declaration before the references and Section 2.6.
- CRediT: Afifah Fauziah dan Nadia Faraj Alyafaatin Simbolon: C, So, Fo, I, D, O, Vi. M. Syamsuddin Wisnubroto dan Indah Suciati: M, Va, E, Su.

## Abstract
""")

cp = f"{I}/CATATAN_JAIC.md"
s = open(cp).read()
a = s.index("## A. Yang harus diselesaikan sebelum submit")
b = s.index("## B. Perbedaan dari versi JMSK")
rest = s[b:]
for old, new in (("## G. ", "## H. "), ("## F. ", "## G. "), ("## E. ", "## F. "), ("## D. ", "## E. "), ("## C. ", "## D. "), ("## B. ", "## C. ")):
    assert rest.count(old) == 1, old
    rest = rest.replace(old, new)
front = """## A. Sudah diisi (3 Desember 2026), mohon dibaca ulang
- **CRediT** mengikuti pola draf JAIC Kelompok 5, yang menurut catatannya sudah dikonfirmasi pembimbing: mahasiswa C, So, Fo, I,
  D, O, Vi; kedua dosen M, Va, E, Su. (Draf Kelompok 21 memakai pola yang agak berbeda.) Pastikan sesuai kontribusi nyata.
- **Funding:** "Authors state no funding involved."
- **Data & code availability:** kode tersedia dari penulis korespondensi bila diminta.
- **Deklarasi AI** sebelum References dan satu kalimat di Subbab 2.6, mengikuti https://jurnal.polibatam.ac.id/index.php/JAIC/ai .
  Deklarasi menyatakan penulis telah meninjau dan menyunting keluaran AI, jadi semua penulis harus benar-benar membacanya.
- **Alamat** disamakan dengan draf JAIC Anda yang lain (Way Huwi).
- **Versi anonim** dibuat karena JAIC memakai telaah *double-anonymous*. Nama masih muncul di daftar pustaka [14] dan [15].
- **Berkas RIS** 18 pustaka: `../04_Metadata_OJS/Referensi_JAIC.ris`.
- Sorotan kuning sudah tidak ada. Versi sebelum diisi disimpan di `arsip_sebelum_diisi/`.

## B. Masih harus dilakukan sebelum submit
1. Semua penulis membaca naskah utuh, memeriksa pustaka dan kode (diwajibkan kebijakan AI JAIC), serta menyetujui versi akhir
   dan urutan penulis.
2. **Similarity** (iThenticate/Turnitin) di bawah 20% dan paling banyak 3% per sumber.
3. Pastikan naskah tidak sedang diajukan ke jurnal lain, termasuk JMSK.
4. Pedoman JAIC meminta Zotero, Mendeley, atau EndNote bergaya IEEE. Pustaka di naskah diketik biasa; bila diminta, impor
   berkas RIS lalu sisipkan ulang sitasinya.
5. Cek email Indah Suciati: naskah ini memakai indah.suciati@sd.itera.ac.id (dari draf asli kelompok), sedangkan draf
   Kelompok 5 memakai indah.suciati@itera.ac.id.
6. Pustaka [15] (Syaputra dkk.) tanpa DOI dan teks lengkapnya belum saya baca; cek klaim SMOTE/SMOTEENN.
7. Batas kelas 5 dan 20 mm/hari ditulis sebagai pilihan penulis. Bila ada sumber resmi, tambahkan.
8. APC Rp500.000 bila diterima (periksa lagi di situs jurnal).

"""
open(cp, "w").write(s[:a] + front + rest)
edit(cp, "    python jaic_bangun.py JAIC_Template_2027.docx <folder_hasil> <fig> <naskah_JMSK.docx> <keluaran.docx>",
     "    python jaic_bangun.py JAIC_Template_2027.docx <folder_hasil> <fig> <naskah_JMSK.docx> <keluaran.docx> [anon]\n(Jangan menimpa naskah yang sudah disunting tangan.)")

open(f"{D}/BACA_DULU.md", "w").write(f"""# Paket submit JAIC - Kelompok 6

Jurnal: Journal of Applied Informatics and Computing (JAIC), Politeknik Negeri Batam. Naskah berbahasa Inggris, 12 halaman.
Angka dan gambar berasal dari Google Colab (3 Desember 2026). Pernyataan penulis sudah diisi.

**Sebelum submit**, selesaikan butir B di `05_Internal_JANGAN_DIUNGGAH/CATATAN_JAIC.md`.

| Folder | Isi | Unggah ke OJS? |
|---|---|---|
| 01_Naskah | `{MAIN}` dan versi anonim `{ANON}` | Ya (telaah double-anonymous) |
| 02_Gambar | Gambar 1-6 resolusi penuh | Hanya bila diminta editor |
| 03_Kode_dan_Data | Notebook Colab, data, keluaran, skrip gambar | Opsional (suplemen) |
| 04_Metadata_OJS | Isian formulir dan `Referensi_JAIC.ris` | Disalin ke formulir |
| 05_Internal_JANGAN_DIUNGGAH | Catatan, skrip, arsip | Tidak |
""")
print("paket diperbarui")
