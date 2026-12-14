# Metadata untuk formulir OJS JAIC

Disalin dari naskah dengan angka Google Colab (3 Desember 2026).

## Title
Next-Day Rainfall Intensity Classification in the Way Sekampung Watershed

## Authors (urut)
| No | Nama | Email | Afiliasi | Korespondensi |
|---|---|---|---|---|
| 1 | Afifah Fauziah | afifah.123450002@student.itera.ac.id | Data Science Study Program, Faculty of Science, Institut Teknologi Sumatera | |
| 2 | Nadia Faraj Alyafaatin Simbolon | nadia.123450092@student.itera.ac.id | sama | |
| 3 | M. Syamsuddin Wisnubroto | syamsuddin.wisnubroto@sd.itera.ac.id | sama | Ya |
| 4 | Indah Suciati | indah.suciati@sd.itera.ac.id | sama | |

Negara: Indonesia. Bahasa naskah: English.

## Alamat korespondensi
Jl. Terusan Ryacudu, Way Huwi, Jati Agung, Lampung Selatan, Lampung 35365, Indonesia

## Pernyataan (sama dengan naskah)
- Funding: Authors state no funding involved.
- Conflict of interest: Authors state no conflict of interest.
- Data & code availability: data openly available from the NASA POWER Project (https://power.larc.nasa.gov/); code and processed results from the corresponding author upon reasonable request.
- Generative AI: Claude (Claude Sonnet 5.5, Anthropic) was used; see the declaration before the references and Section 2.6.
- CRediT: Afifah Fauziah dan Nadia Faraj Alyafaatin Simbolon: C, So, Fo, I, D, O, Vi. M. Syamsuddin Wisnubroto dan Indah Suciati: M, Va, E, Su.

## Abstract
Daily rainfall prediction supports hydrometeorological risk mitigation in the Way Sekampung Watershed, Lampung, Indonesia. This study compares Random Forest (RF), Extreme Gradient Boosting (XGBoost), and Support Vector Machine (SVM) for classifying next-day rainfall into four intensity classes, with heavy rain defined as at least 50 mm/day. Daily NASA Prediction of Worldwide Energy Resources (POWER) data (2015–2025) from three grid points were converted into 24 features. The data were split chronologically (training 2015–2022, validation 2023, test 2024–2025), class imbalance was handled by class weighting, and the model was selected by validation macro-F1. XGBoost was selected (0.386), above RF (0.369) and SVM (0.369); however, across 30 random seeds it exceeded RF in only 15 runs, so the selection is unstable. On the test set, RF reached an accuracy of 0.590 and a macro-F1 of 0.380, XGBoost 0.567 and 0.356, and SVM 0.507 and 0.344. XGBoost’s macro-F1 was about twice that of a majority-class baseline (0.175) but only marginally above that of a persistence baseline (0.351), with lower accuracy; only RF exceeded persistence on both measures. None of the seven heavy-rain test days was detected. These results offer only a preliminary basis for early warning.

## Keywords
Class Imbalance; NASA POWER; Persistence Baseline; Random Forest; Support Vector Machine; XGBoost

## References
[1] O. L. Abiola, O. S. Abayomi, A. O. Olugbenga, O. T. Omoyeni, and A. A. Ademola, “Daily rainfall prediction in Lagos using logistic regression, random forest, and support vector machine with web development,” African Scientific Reports, vol. 5, no. 3, p. 541, 2026, doi: 10.46481/asr.2026.5.3.541.

[2] R. Hidayat, “Analyzing the performance of machine learning architectures in predicting Padang’s precipitation,” Inferensi, vol. 9, no. 1, pp. 41–52, 2026, doi: 10.12962/j27213862.v9i1.9455.

[3] A. Wasono, Y. K. Sari, S. Sangkawati, and H. Nugroho, “Analisis debit banjir berdasarkan data curah hujan pada DAS Sekampung menggunakan pemodelan HEC-HMS,” Agregat, vol. 7, no. 2, pp. 686–692, 2022.

[4] Mashuri, M. G. I. Mardika, and M. J. R. Fiqri, “Studi persebaran banjir menggunakan software HEC-RAS 2D v6.2 hulu DAS Way Sekampung (studi kasus: Sungai Way Mincang),” Paduraksa: J. Tek. Sipil Univ. Warmadewa, vol. 12, no. 1, pp. 97–105, 2023, doi: 10.22225/pd.12.1.6105.97-105.

[5] A. A. M. Ramadani and D. Wijayanto, “Classification of daily rainfall using XGBoost on imbalanced data in the Special Region of Yogyakarta,” J. Teknoif Tek. Inform. Inst. Teknol. Padang, vol. 14, no. 1, pp. 59–67, 2026, doi: 10.21063/jtif.2026.V14.1.59-67.

[6] H. He and E. A. Garcia, “Learning from imbalanced data,” IEEE Trans. Knowl. Data Eng., vol. 21, no. 9, pp. 1263–1284, 2009, doi: 10.1109/TKDE.2008.239.

[7] I. G. N. P. Dharmayasa, C. A. Simatupang, and D. M. Sinaga, “NASA Power’s: An alternative rainfall data resources for hydrology research and planning activities in Bali Island, Indonesia,” J. Infrastruct. Plan. Eng., vol. 1, no. 1, pp. 1–7, 2022, doi: 10.22225/jipe.1.1.2022.1-7.

[8] L. P. Darman, Januhariadi, M. P. Yudha, and Aslan, “Assessment of NASA POWER reanalysis products as data resources alternative for weather monitoring in West Sumbawa, Indonesia,” E3S Web Conf., vol. 485, p. 06006, 2024, doi: 10.1051/e3sconf/202448506006.

[9] R. Gelaro et al., “The Modern-Era Retrospective Analysis for Research and Applications, Version 2 (MERRA-2),” J. Clim., vol. 30, no. 14, pp. 5419–5454, 2017, doi: 10.1175/JCLI-D-16-0758.1.

[10] Badan Meteorologi, Klimatologi, dan Geofisika, Peraturan BMKG Nomor 9 Tahun 2010 tentang Prosedur Standar Operasional Pelaksanaan Peringatan Dini, Pelaporan, dan Diseminasi Informasi Cuaca Ekstrim (revoked by Peraturan BMKG Nomor 9 Tahun 2022). Jakarta, 2010. Accessed: Dec. 2, 2026. [Online]. Available: https://pasal.id/peraturan/perban/peraturan-bmkg-no-9-tahun-2010

[11] L. Breiman, “Random forests,” Mach. Learn., vol. 45, no. 1, pp. 5–32, 2001, doi: 10.1023/A:1010933404324.

[12] T. Chen and C. Guestrin, “XGBoost: A scalable tree boosting system,” in Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining, 2016, pp. 785–794, doi: 10.1145/2939672.2939785.

[13] C. Cortes and V. Vapnik, “Support-vector networks,” Mach. Learn., vol. 20, no. 3, pp. 273–297, 1995, doi: 10.1007/BF00994018.

[14] E. Fiola, R. Neliyana, T. Y. R. N. Rohmah, M. S. Wisnubroto, and F. Farid, “Product quality classification based on machine learning in the quality control system of the laser metal deposition process,” Telcomatics, vol. 10, no. 2, pp. 110–118, 2025, doi: 10.37253/telcomatics.v10i2.11432.

[15] H. D. Syaputra, M. S. Wisnubroto, F. Farid, H. S. Ramadhan, and D. R. Luthfi, “Penerapan metode ensemble learning untuk prediksi churn customer pada layanan telekomunikasi,” J. RESTIKOM: Riset Tek. Inform. dan Komput., vol. 8, no. 1, pp. 515–525, 2026, doi: 10.52005/vj4thk71.

[16] N. V. Chawla, K. W. Bowyer, L. O. Hall, and W. P. Kegelmeyer, “SMOTE: Synthetic minority over-sampling technique,” J. Artif. Intell. Res., vol. 16, pp. 321–357, 2002, doi: 10.1613/jair.953.

[17] F. Pedregosa et al., “Scikit-learn: Machine learning in Python,” J. Mach. Learn. Res., vol. 12, pp. 2825–2830, 2011.

[18] M. Sokolova and G. Lapalme, “A systematic analysis of performance measures for classification tasks,” Inf. Process. Manag., vol. 45, no. 4, pp. 427–437, 2009, doi: 10.1016/j.ipm.2009.03.002.
