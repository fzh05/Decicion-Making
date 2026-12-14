"""Write the 18 references of the JAIC manuscript as a RIS file (for Mendeley/Zotero). Usage: buat_ris.py <out.ris>
Types CONF and RPRT, not CPAPER and GOVDOC: Mendeley Reference Manager 2.153 rejected those on import (8 Dec 2026)."""
import sys
R = [  # (type, authors, title, venue, volume, issue, first page, last page, year, doi, url) in order of citation
 ("JOUR", "Abiola, O. L.;Abayomi, O. S.;Olugbenga, A. O.;Omoyeni, O. T.;Ademola, A. A.", "Daily rainfall prediction in Lagos using logistic regression, random forest, and support vector machine with web development", "African Scientific Reports", "5", "3", "541", "", "2026", "10.46481/asr.2026.5.3.541", ""),
 ("JOUR", "Hidayat, R.", "Analyzing the performance of machine learning architectures in predicting Padang's precipitation", "Inferensi", "9", "1", "41", "52", "2026", "10.12962/j27213862.v9i1.9455", ""),
 ("JOUR", "Wasono, A.;Sari, Y. K.;Sangkawati, S.;Nugroho, H.", "Analisis debit banjir berdasarkan data curah hujan pada DAS Sekampung menggunakan pemodelan HEC-HMS", "Agregat", "7", "2", "686", "692", "2022", "", ""),
 ("JOUR", "Mashuri;Mardika, M. G. I.;Fiqri, M. J. R.", "Studi persebaran banjir menggunakan software HEC-RAS 2D v6.2 hulu DAS Way Sekampung (studi kasus: Sungai Way Mincang)", "Paduraksa: Jurnal Teknik Sipil Universitas Warmadewa", "12", "1", "97", "105", "2023", "10.22225/pd.12.1.6105.97-105", ""),
 ("JOUR", "Ramadani, A. A. M.;Wijayanto, D.", "Classification of daily rainfall using XGBoost on imbalanced data in the Special Region of Yogyakarta", "Jurnal Teknoif Teknik Informatika Institut Teknologi Padang", "14", "1", "59", "67", "2026", "10.21063/jtif.2026.V14.1.59-67", ""),
 ("JOUR", "He, H.;Garcia, E. A.", "Learning from imbalanced data", "IEEE Transactions on Knowledge and Data Engineering", "21", "9", "1263", "1284", "2009", "10.1109/TKDE.2008.239", ""),
 ("JOUR", "Dharmayasa, I. G. N. P.;Simatupang, C. A.;Sinaga, D. M.", "NASA Power's: An alternative rainfall data resources for hydrology research and planning activities in Bali Island, Indonesia", "Journal of Infrastructure Planning and Engineering", "1", "1", "1", "7", "2022", "10.22225/jipe.1.1.2022.1-7", ""),
 ("CONF", "Darman, L. P.;Januhariadi;Yudha, M. P.;Aslan", "Assessment of NASA POWER reanalysis products as data resources alternative for weather monitoring in West Sumbawa, Indonesia", "E3S Web of Conferences", "485", "", "06006", "", "2024", "10.1051/e3sconf/202448506006", ""),
 ("JOUR", "Gelaro, R.;McCarty, W.;Suárez, M. J.;Todling, R.;Molod, A.;Takacs, L.;Randles, C. A.;Darmenov, A.;Bosilovich, M. G.;Reichle, R.;Wargan, K.;Coy, L.;Cullather, R.;Draper, C.;Akella, S.;Buchard, V.;Conaty, A.;da Silva, A. M.;Gu, W.;Kim, G.-K.;Koster, R.;Lucchesi, R.;Merkova, D.;Nielsen, J. E.;Partyka, G.;Pawson, S.;Putman, W.;Rienecker, M.;Schubert, S. D.;Sienkiewicz, M.;Zhao, B.", "The Modern-Era Retrospective Analysis for Research and Applications, Version 2 (MERRA-2)", "Journal of Climate", "30", "14", "5419", "5454", "2017", "10.1175/JCLI-D-16-0758.1", ""),
 ("RPRT", "Badan Meteorologi, Klimatologi, dan Geofisika", "Peraturan BMKG Nomor 9 Tahun 2010 tentang Prosedur Standar Operasional Pelaksanaan Peringatan Dini, Pelaporan, dan Diseminasi Informasi Cuaca Ekstrim", "Jakarta", "", "", "", "", "2010", "", "https://pasal.id/peraturan/perban/peraturan-bmkg-no-9-tahun-2010"),
 ("JOUR", "Breiman, L.", "Random forests", "Machine Learning", "45", "1", "5", "32", "2001", "10.1023/A:1010933404324", ""),
 ("CONF", "Chen, T.;Guestrin, C.", "XGBoost: A scalable tree boosting system", "Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining", "", "", "785", "794", "2016", "10.1145/2939672.2939785", ""),
 ("JOUR", "Cortes, C.;Vapnik, V.", "Support-vector networks", "Machine Learning", "20", "3", "273", "297", "1995", "10.1007/BF00994018", ""),
 ("JOUR", "Fiola, E.;Neliyana, R.;Rohmah, T. Y. R. N.;Wisnubroto, M. S.;Farid, F.", "Product quality classification based on machine learning in the quality control system of the laser metal deposition process", "Telcomatics", "10", "2", "110", "118", "2025", "10.37253/telcomatics.v10i2.11432", ""),
 ("JOUR", "Syaputra, H. D.;Wisnubroto, M. S.;Farid, F.;Ramadhan, H. S.;Luthfi, D. R.", "Penerapan metode ensemble learning untuk prediksi churn customer pada layanan telekomunikasi", "Jurnal RESTIKOM: Riset Teknik Informatika dan Komputer", "8", "1", "515", "525", "2026", "10.52005/vj4thk71", ""),
 ("JOUR", "Chawla, N. V.;Bowyer, K. W.;Hall, L. O.;Kegelmeyer, W. P.", "SMOTE: Synthetic minority over-sampling technique", "Journal of Artificial Intelligence Research", "16", "", "321", "357", "2002", "10.1613/jair.953", ""),
 ("JOUR", "Pedregosa, F.;Varoquaux, G.;Gramfort, A.;Michel, V.;Thirion, B.;Grisel, O.;Blondel, M.;Prettenhofer, P.;Weiss, R.;Dubourg, V.;Vanderplas, J.;Passos, A.;Cournapeau, D.;Brucher, M.;Perrot, M.;Duchesnay, E.", "Scikit-learn: Machine learning in Python", "Journal of Machine Learning Research", "12", "", "2825", "2830", "2011", "", ""),
 ("JOUR", "Sokolova, M.;Lapalme, G.", "A systematic analysis of performance measures for classification tasks", "Information Processing & Management", "45", "4", "427", "437", "2009", "10.1016/j.ipm.2009.03.002", ""),
]
assert len(R) == 18
out = []
for ty, au, ti, ve, vl, iss, sp, ep, py, doi, url in R:
    out.append(f"TY  - {ty}")
    out += [f"AU  - {a}" for a in au.split(";") if a] if ty != "RPRT" else [f"AU  - {au},"]
    out.append(f"TI  - {ti}")
    for tag, val in (("CY" if ty == "RPRT" else "T2", ve), ("VL", vl), ("IS", iss), ("SP", sp), ("EP", ep), ("PY", py), ("DO", doi), ("UR", url)):
        if val:
            out.append(f"{tag}  - {val}")
    out += ["ER  - ", ""]
open(sys.argv[1], "w").write("\n".join(out))
print("entri:", len(R))
