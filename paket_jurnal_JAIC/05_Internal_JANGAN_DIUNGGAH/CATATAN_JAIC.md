# Catatan penyusunan versi JAIC (3 Desember 2026)

## A. Sudah diisi (3 Desember 2026), mohon dibaca ulang
- **CRediT** mengikuti pola draf JAIC Kelompok 5, yang menurut catatannya sudah dikonfirmasi pembimbing: mahasiswa C, So, Fo, I,
  D, O, Vi; kedua dosen M, Va, E, Su. (Draf Kelompok 21 memakai pola yang agak berbeda.) **Dikonfirmasi sudah sesuai oleh pembimbing, 3 Desember 2026.**
- **Funding:** "Authors state no funding involved."
- **Data & code availability:** kode tersedia dari penulis korespondensi bila diminta.
- **Deklarasi AI** sebelum References, mengikuti https://jurnal.polibatam.ac.id/index.php/JAIC/ai (kalimat di Subbab 2.6
  dihapus atas keputusan pengguna, 9 Desember 2026; lihat N).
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
4. Pedoman JAIC meminta Zotero, Mendeley, atau EndNote bergaya IEEE. Berkas `_mendeley` sudah berisi field berformat
   Mendeley (butir K). SELESAI 8 Desember 2026: diuji pada salinan dengan Mendeley Cite, dikenali dan terkonversi
   tanpa mengubah teks (lihat M). Naskah unggahan sengaja tidak dikonversi.
5. Cek email Indah Suciati: naskah ini memakai indah.suciati@sd.itera.ac.id (dari draf asli kelompok), sedangkan draf
   Kelompok 5 memakai indah.suciati@itera.ac.id.
6. Pustaka [15] (Syaputra dkk.): DOI sudah ditambahkan dan klaim cocok dengan abstraknya; teks lengkapnya belum dibaca
   (laman jurnal menolak akses otomatis).
7. Batas kelas 5 dan 20 mm/hari ditulis sebagai pilihan penulis. Bila ada sumber resmi, tambahkan.
8. APC: angka Rp500.000 yang dicatat sebelumnya TIDAK ditemukan di halaman beranda, submissions, author guidelines, AI,
   dan plagiarism pada 4 Desember 2026. Tanyakan ke editor bila perlu.

## C. Perbedaan dari versi JMSK
- Bahasa Inggris; susunan mengikuti template JAIC (INTRODUCTION, METHOD, RESULT AND DISCUSSION, CONCLUSION, pernyataan wajib).
- Judul menjadi "Next-Day Rainfall Intensity Classification in the Way Sekampung Watershed" (9 kata, tanpa nama metode,
  sesuai petunjuk template).
- Abstrak 184 kata, 6 kata kunci.
- Tabel nilai identik antartitik diringkas ke teks Subbab 2.2; tabel pembagian data dan proporsi kelas digabung (Table 3);
  daftar fitur menjadi Table 2; tiga matriks konfusi digabung menjadi Figure 5.
- Semua gambar dibuat ulang berlabel Inggris; diagram alir disusun ulang.
- Sitasi gaya IEEE, 18 pustaka (15 artikel jurnal). Pustaka tambahan: MERRA-2 (Gelaro dkk.), He & Garcia, SMOTE (Chawla dkk.),
  Sokolova & Lapalme, scikit-learn (Pedregosa dkk.). DOI empat yang pertama dicek di Crossref.
- Pernyataan bahwa meteorologi NASA POWER bersumber dari MERRA-2 sesuai keterangan "sources" pada API NASA POWER.
- Acknowledgements memakai kalimat rujukan dari https://power.larc.nasa.gov/docs/referencing/ . NASA POWER juga meminta
  tautan publikasi dikirim ke alamat yang tercantum di halaman itu setelah artikel terbit.

## D. Bagian yang diisi jurnal
Riwayat artikel (Received/Revised/Accepted), volume, nomor, halaman, dan DOI pada kepala/kaki halaman dibiarkan seperti template.

## E. Angka Google Colab (3 Desember 2026)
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

## F. Pemeriksaan yang sudah dilakukan
- Audit otomatis (`skrip/jaic_audit.py`): 0 masalah. Naskah dibangun ulang dari isi paket dan teksnya identik.
- Dilihat di Microsoft Word: 12 halaman (batas template untuk artikel penelitian 12, pedoman jurnal 4-15). Bila isi
  ditambah, Figure 6 dapat diperkecil.
- Setelah pernyataan diisi: audit kedua naskah 0 masalah dan tanpa sorotan kuning; naskah utama di Word 12 halaman, tabel CRediT
  dan deklarasi AI sudah dilihat. Versi anonim tidak dibuka di Word; pemindaian isinya hanya menemukan nama pada pustaka [14]-[15].

## G. Berbagi berkas di Google Drive
Notebook (dan kemungkinan folder proyek) dapat **diedit oleh siapa pun di domain itera.ac.id yang punya tautan**.
Karena itu Colab menonaktifkan "Run all". Sebelum dijalankan, isi kode dicocokkan dengan salinan asli dan sama.
Pertimbangkan membatasi akses di pengaturan berbagi Drive.

## H. Membangun ulang naskah
    python buat_gambar_jaic.py <data_raw> <output> <fig>
    python jaic_bangun.py JAIC_Template_2027.docx <folder_hasil> <fig> <naskah_JMSK.docx> <keluaran.docx> [anon]
(Jangan menimpa naskah yang sudah disunting tangan.)
    python jaic_audit.py <keluaran.docx> JAIC_Template_2027.docx <folder_hasil>
`<folder_hasil>` berisi `data_raw/` dan `output/` (dengan `hasil.json`), misalnya `03_Kode_dan_Data/`.
Persamaan disalin dari naskah JMSK di `../Siap Submit JMSK/01_Naskah/`.

## I. Cek menyeluruh (3 Desember 2026, malam)
Sudah cocok: Tabel 1, 3, 4, 5, 6 dan kedua baseline dihitung ulang dari data mentah dan keluaran Colab; metode sama dengan
kode notebook; IMERG_PRECTOT memang kosong di ketiga titik; metadata 14 DOI cocok dengan Crossref; klaim pustaka [1], [2],
[3], [5] dicek di teks lengkap dan [4], [7], [8], [14], [15] di abstrak; versi anonim, metadata, RIS, dan keluaran konsisten.

Perbaikan yang DITERAPKAN (berkas `Naskah_JAIC_WaySekampung_Kelompok6_final.docx` dan `Naskah_JAIC_WaySekampung_Kelompok6_final_Anonim.docx`; versi sebelumnya di `arsip_sebelum_cek/`):
1. Abstrak memanjangkan XGBoost dan POWER (192 kata).
2. "API" kini hanya untuk Antecedent Precipitation Index.
3. Pustaka [15] diberi DOI 10.52005/vj4thk71; Kesimpulan menulis "SMOTE-based resampling".
4. Subbab 2.5 hanya mengutip [1] untuk pembagian kronologis.
5. Dibuat `03_Kode_dan_Data/Olah_Data_Final_DM_Colab_anonim.ipynb` tanpa nama penulis.
Opsional, belum diterapkan: menulis C = 1 dan gamma = scale (bawaan) untuk SVM.
Pustaka [3]: laman jurnal mencetak DOI 10.30651/ag.v7i2.14871, tetapi DOI itu tidak terdaftar (404); jangan ditambahkan.

Sesudah perbaikan: audit dan hitung ulang mandiri 0 masalah pada kedua naskah.
Belum diperiksa: tampilan kedua naskah "_final" di Word, termasuk jumlah halaman (sebelum perbaikan 12). Word tertahan
dialog "Grant File Access" milik sesi lain.

Cek ulang kedua (3 Desember 2026, 23.10): berkas "_final" tidak berubah sejak dibuat; audit dan hitung ulang mandiri 0 masalah;
versi anonim hanya memuat nama pada pustaka [14]-[15]; metadata, RIS, dan notebook anonim cocok.
DITERAPKAN 4 Desember 2026 pada berkas "_final" (versi sebelumnya di `arsip_sebelum_opsional/`):
- Subbab 3.1: musim hujan "November-April".
- Kata kunci "Rainfall Classification" diganti "Persistence Baseline".
- Subbab 2.6: SVM memakai nilai bawaan scikit-learn C = 1 dan gamma = scale.
Word (4 Desember): naskah utama "_final" 12 halaman dan halaman 1 utuh. Halaman 2-12 dan versi anonim belum dilihat
(jendela Word tidak bisa digulir dari latar belakang).

## J. Cek kesiapan submit (4 Desember 2026, 21.45)
- Kedua berkas "_final" tidak berubah sejak dibangun; audit dan hitung ulang mandiri 0 masalah.
- Salinan keduanya dilihat di Word dalam tampilan 12 halaman (skala 25%): masing-masing 12 halaman, gambar dan tabel utuh,
  tidak ada halaman kosong; versi anonim memakai "Author 1-4" dan keterangan penulis dihapus. Teks tidak dibaca dari
  tampilan ini (diperiksa lewat audit).
- Situs JAIC: "Paper Submission: Open year-round", tidak ada pengumuman penutupan. Checklist submissions: belum pernah
  terbit/tidak di jurnal lain; memakai template; memakai Zotero/Mendeley/EndNote gaya IEEE (kiriman bisa dikembalikan bila
  tidak dipatuhi). Similarity diperiksa editor dengan iThenticate: di bawah 20%, paling banyak 3% per sumber.
- Salinan `cek_render/render_utama.docx` dibuat untuk pemeriksaan; dialog Save As di jendelanya tidak bisa ditutup dari
  latar belakang. Tekan Cancel, tutup, lalu folder `cek_render` boleh dihapus.

## K. Sitasi berfield Mendeley (4 Desember 2026, 22.00)
- Berkas baru: `01_Naskah/Naskah_JAIC_WaySekampung_Kelompok6_mendeley.docx` dan `..._mendeley_Anonim.docx`.
- 36 sitasi menjadi field `ADDIN CSL_CITATION` dan daftar pustaka menjadi field `ADDIN Mendeley Bibliography
  CSL_BIBLIOGRAPHY`, format yang sama dengan template JAIC. Data 18 pustaka diambil dari berkas RIS.
- Field dibuat dengan skrip (`skrip/sisip_mendeley.py`), BUKAN oleh plugin Mendeley, dan tidak tertaut ke pustaka akun
  Mendeley mana pun. Teks yang tampak identik dengan versi `_final`; audit dan hitung ulang 0 masalah; Word membuka
  versi bernama tanpa galat, 12 halaman. Versi anonim berfield belum dibuka di Word.
- Mendeley Cite meminta konversi untuk field jenis ini dan konversinya tidak bisa dibalik:
  https://www.elsevier.support/mendeley/answer/can-i-use-documents-containing-citations-made-with-the-citation-plugin-available-with-mendeley-desktop-with-mendeley-cite
  Pengenalan oleh Mendeley BELUM diuji. Uji pada salinan. Jangan tekan "refresh" daftar pustaka tanpa memeriksa hasilnya
  (format bisa berubah, misalnya [10]).
- Membangun ulang naskah dengan `jaic_bangun.py` menghilangkan field; jalankan lagi
  `sisip_mendeley.py <masuk.docx> Referensi_JAIC.ris <keluar.docx>`.
- Versi tanpa field disalin ke `arsip_sebelum_mendeley/`.

## L. Cek konsistensi dan pembulatan (8 Desember 2026)
- Cek menyeluruh ulang: audit dan hitung ulang mandiri 0 masalah pada kedua naskah `_mendeley`. Matriks konfusi, Tabel 3-6,
  seed, dan permutation importance dihitung ulang manual dari keluaran Colab dan cocok. Abstrak dan kata kunci sama di naskah,
  `Metadata_JAIC.md`, dan properti dokumen. RIS 18 pustaka dan README cocok. Versi anonim hanya berbeda di nama, afiliasi,
  dan inisial MSW; properti dokumen dan notebook anonim tanpa nama.
- DITERAPKAN pada kedua naskah `_mendeley` (Subbab 3.3): recall kelas sedang SVM 29/80 = 36.25% kini ditulis 36.3% (sebelumnya
  36.2%) dan XGBoost 21/80 = 26.25% kini 26.3% (sebelumnya 26.2%), dengan pembulatan setengah ke atas. Hanya
  `word/document.xml` yang berubah; 36 field sitasi Mendeley dan daftar pustaka tetap utuh. Versi sebelumnya di
  `arsip_sebelum_pembulatan/`.
- `skrip/jaic_bangun.py`: fungsi `f1` kini membulatkan setengah ke atas. Bangun ulang uji: hanya paragraf itu yang berubah.
- Belum dibuka di Word sesudah perubahan (jumlah karakter sama, jadi tata letak tidak berubah); textutil membuka keduanya.
- `..._final.docx` lama di `01_Naskah/` TIDAK diubah (masih 36.2%/26.2%); jangan diunggah.
- Perlu dikonfirmasi: deklarasi AI dan Subbab 2.6 menyebut "Claude Sonnet 5.5". Pemeriksaan 8 Desember memakai Claude Opus 5.5;
  model pada sesi sebelumnya tidak tercatat.
- Cek kesesuaian template (8 Desember 2026, sesudah pembulatan): ukuran kertas, margin, section, gaya, header/footer
  (hanya judul pendek dan nama penulis yang beda), gaya judul dan subjudul, persamaan (tab tengah dan kanan), keterangan
  gambar di bawah dan tabel di atas (Cambria 8 pt), pustaka 8 pt dengan nama jurnal miring, dan bagian wajib sama dengan
  template. Salinan kedua naskah dirender ke PDF oleh Word: masing-masing 12 halaman, halaman 1 sama tata letaknya dengan
  template. Beda kecil yang dibiarkan: kepala tabel tebal dan kolom teks rata kiri (contoh template tidak tebal dan rata
  tengah), jarak sebelum/sesudah keterangan sedikit berbeda, email penulis korespondensi bukan hyperlink.
- DITERAPKAN atas permintaan pengguna (8 Desember 2026), lewat `skrip/samakan_template.py`, pada kedua naskah `_mendeley`
  (versi sebelumnya di `arsip_sebelum_samakan_template/`):
  1. Tabel 1-6: baris judul tidak tebal dan semua sel rata tengah seperti contoh tabel template, termasuk kolom
     "Features" di Table 2 (atas permintaan pengguna; awalnya dibiarkan rata kiri).
  2. Keterangan tabel tanpa spasi tambahan (seperti "Table 1." template); keterangan gambar 3 pt sebelum dan sesudah
     (seperti "Figure 1." template).
  3. Email penulis korespondensi menjadi hyperlink mailto bergaya Hyperlink (versi anonim tidak punya email).
  Hanya `word/document.xml` (dan `document.xml.rels` di versi bernama) yang berubah; teks identik, 36 field Mendeley
  utuh, audit dan hitung ulang 0 masalah. Salinan dirender ke PDF oleh Word: keduanya 12 halaman; halaman 1, 4, dan 7
  dilihat.
- Bila naskah dibangun ulang: `jaic_bangun.py` -> `sisip_mendeley.py` -> `samakan_template.py <masuk.docx> <keluar.docx>`.
- Kolom "Features" Table 2 dijadikan rata tengah (8 Desember 2026): kedua naskah dibuat ulang dari
  `arsip_sebelum_samakan_template/` dengan skrip yang sudah diperbarui; dibanding versi sebelumnya hanya 6 sel itu yang
  berubah. Audit dan hitung ulang 0 masalah, 36 field utuh, Word: 12 halaman.
- Dua salinan render di ~/Library/Containers/com.microsoft.Word/Data/cek_jaic/ sudah ditutup pengguna dan folder itu
  dihapus (8 Desember 2026).
- DITERAPKAN atas keputusan pengguna (8 Desember 2026): nama model AI di Subbab 2.6 dan deklarasi AI kini "Claude Opus 5.5"
  (sebelumnya "Claude Sonnet 5.5") pada kedua naskah `_mendeley`, `04_Metadata_OJS/Metadata_JAIC.md`, `skrip/jaic_bangun.py`,
  dan `skrip/paket_isi.py`. Versi sebelumnya di `arsip_sebelum_ganti_model_ai/`. Audit dan hitung ulang 0 masalah,
  36 field utuh. `..._final.docx` lama tidak diubah. Butir "perlu dikonfirmasi" soal nama model di atas sudah selesai.

## M. Uji Mendeley (dijalankan 8 Desember 2026, lewat Computer use)
- Mendeley Reference Manager 2.153.0: `Referensi_JAIC.ris` diimpor lewat Add references > Import library > RIS.
  Impor pertama hanya memasukkan 15 dari 18 entri; tipe `CPAPER` (Darman, Chen) dan `GOVDOC` (BMKG) ditolak.
  Ketiganya diimpor ulang sebagai `CONF`/`RPRT`. Ke-18 entri dimasukkan ke koleksi uji "Uji JAIC K6" (masih ada di
  pustaka Mendeley; duplikat dengan entri lama: Syaputra, Pedregosa, Chen/XGBoost).
- Word + Mendeley Cite, pada salinan saja: add-in langsung mengenali field sebagai "citations created with the original
  MS Word plugin". Wizard: Make a copy > gaya tidak terdeteksi, dipilih "IEEE Reference Guide version 11.29.2023" >
  Update document > "Document successfully updated".
- Hasil `bandingkan_mendeley.py` (salinan disimpan sebagai `uji_mendeley/UJI_Mendeley_salinan_SETELAH_KONVERSI.docx`):
  - 36 field CSL_CITATION + 1 bibliografi menjadi 36 content control MENDELEY_CITATION + 1 MENDELEY_BIBLIOGRAPHY.
  - Sitasi di teks (urutan baca) sama persis; paragraf badan naskah tidak ada yang berubah; 18 entri pustaka.
  - Bibliografi dirender ulang oleh CSL IEEE Mendeley; 2 entri berbeda tulisan:
    [10] BMKG: judul jadi bertanda kutip dan "Accessed: Dec. 02, 2026";
    [12] XGBoost: nama prosiding ditulis penuh ("Proceedings of the 22nd ACM SIGKDD International Conference on ...")
    dan ". doi:" bukan ", doi:".
  - Format bibliografi hilang: ukuran 8 pt (sz 16) dan indentasi gantung 426 lenyap; run hanya membawa warna, jadi
    ikut gaya Normal (sekitar 10 pt) dengan gantung 640. Render Word tetap 12 halaman, nama jurnal tetap miring.
- Kesimpulan: field naskah valid untuk Mendeley. Naskah unggahan di `01_Naskah` TIDAK dikonversi (tidak berubah,
  diperiksa dengan shasum). Jika kelak dikonversi ke Mendeley Cite, sesudah sitasi terakhir pilih bibliografi lalu set
  8 pt dan indentasi gantung, dan cek ulang [10] serta [12].
- Pembersihan (atas persetujuan pengguna): 18 pustaka uji dipindahkan ke Trash Mendeley (masih bisa dipulihkan);
  entri lama (Syaputra, Pedregosa, Chen/XGBoost, ditambahkan 5 Des 2026) tetap ada. Koleksi "Uji JAIC K6" kini kosong.
- RIS paket diubah atas permintaan pengguna (8 Desember 2026): `04_Metadata_OJS/Referensi_JAIC.ris` kini memakai tipe
  `CONF` (Darman [8], Chen [12]) dan `RPRT` (BMKG [10]) menggantikan `CPAPER`/`GOVDOC`, supaya ke-18 entri langsung
  masuk ke Mendeley (tipe ini sudah terbukti masuk pada uji di atas). Hanya 3 baris `TY` yang berubah.
  `skrip/buat_ris.py` menulis tipe baru; `skrip/sisip_mendeley.py` menerima tipe lama dan baru, dan dengan kedua RIS
  menghasilkan `document.xml` identik. Naskah di `01_Naskah` tidak berubah. Versi sebelumnya di `arsip_sebelum_ris_conf/`.

## N. Suntingan manual pengguna disamakan ke semua berkas (9 Desember 2026)
- Pengguna menyunting `_final.docx` di Word (8 Des, 23.08). Suntingan: (1) semua penulis berafiliasi 1 (superskrip
  1, 1, 1*, 1; baris afiliasi "1Data Science ..."); (2) baris afiliasi 9 pt (sesuai label "(9 pt)" template; gaya
  Normal tanpa ukuran membuatnya 10 pt); (3) blok korespondensi "..., Institut Teknologi Sumatera, Lampung, Indonesia"
  (pola template "..., Politeknik Negeri Batam, Batam, Indonesia"); (4) kalimat AI di Subbab 2.6 dihapus;
  (5) deklarasi AI diringkas tanpa nama alat. Word juga menulis ulang tanda minus persamaan (1) menjadi tanda hubung;
  itu tidak dianggap suntingan dan naskah tetap memakai minus matematika.
- Kebijakan AI JAIC (dibaca 9 Des 2026): deklarasi harus menyebut nama alat (dan versi/model bila diketahui) dan
  tujuannya; bantuan AI yang material bagi metode sebaiknya diungkap juga di Metode. Pengguna memilih kalimat ringkasnya
  ditambah nama alat: "... used Claude (Claude Opus 5.5, Anthropic) to translate, restructure, and rewrite ...; to edit
  the language; and to check the references and the consistency of reported values against the analysis outputs. The
  authors reviewed and edited the output ...". Bantuan revisi kode dan menjalankan Colab tidak disebut (keputusan
  pengguna). Diperbaiki: "edit" -> "edited" dan "and" sebelum butir terakhir.
- Diterapkan dengan `skrip/terapkan_suntingan_9des.py` (sekali pakai) pada kedua naskah `_mendeley`; hanya
  `word/document.xml` berubah, 36 field sitasi + 1 bibliografi utuh. `_final.docx` dibuat ulang dari `_mendeley.docx`
  dengan `skrip/lepas_field_mendeley.py` (atas pilihan pengguna), jadi kini sama persis isinya, termasuk 36.3%/26.3%.
  Versi sebelumnya (termasuk `_final` suntingan pengguna) di `arsip_sebelum_cek_manual/`.
- Ikut diperbarui: `jaic_bangun.py` (penulis, afiliasi 9 pt, alamat, Subbab 2.6, deklarasi), `paket_isi.py` dan
  `04_Metadata_OJS/Metadata_JAIC.md` (baris Generative AI tanpa "and Section 2.6"), `BACA_DULU.md` (keterangan `_final`).
- Cek: audit template 0 masalah dan hitung ulang mandiri 0 beda pada ketiga naskah; bangun ulang
  `jaic_bangun.py` -> `sisip_mendeley.py` -> `samakan_template.py` menghasilkan teks identik dengan kedua naskah
  `_mendeley`; Word: ketiganya 12 halaman, halaman 1 dilihat.
- Bila naskah dibangun ulang: `jaic_bangun.py` -> `sisip_mendeley.py` -> `samakan_template.py`; `_final` dari hasilnya
  dengan `lepas_field_mendeley.py`. `terapkan_suntingan_9des.py` tidak perlu lagi.


## O. Paragraf pembuka Bab 3 (9 Desember 2026)
- Atas permintaan pengguna, setelah judul "3. RESULT AND DISCUSSION" dan sebelum Subbab 3.1 kini ada satu paragraf
  pengantar (67 kata), formatnya sama dengan paragraf pembuka METHOD (indentasi baris pertama 720, tanpa format run):
  "This section presents and discusses the results. Section 3.1 describes the data, Section 3.2 compares the three
  models with the two baselines on the validation and test sets, Section 3.3 examines per-class performance and the
  confusion matrices, Section 3.4 discusses the effect of distribution differences between periods, Section 3.5
  reports feature importance, and Sections 3.6 and 3.7 compare the results with previous studies and describe the
  limitations." Isi tiap butir sudah dicocokkan dengan judul Subbab 3.1–3.7.
- Disisipkan dengan `skrip/sisip_pembuka_bab3.py` (sekali pakai) pada kedua naskah `_mendeley`; hanya
  `word/document.xml` berubah. `_final` dibuat ulang dengan `lepas_field_mendeley.py`. Versi sebelumnya dan
  `jaic_bangun.py` lama di `arsip_sebelum_pembuka_bab3/`.
- `jaic_bangun.py` ikut diperbarui (P(...) setelah H1("RESULT AND DISCUSSION")); bangun ulang lengkap menghasilkan
  teks dan format paragraf identik dengan ketiga naskah.
- Cek: audit template 0 masalah, hitung ulang mandiri 0 beda, cek format terhadap template 0 beda, 36 field sitasi +
  1 bibliografi utuh; Word: ketiganya tetap 12 halaman (paragraf baru di halaman 5, dilihat).
