# Code and data

- `Olah_Data_Final_DM_Colab.ipynb`: notebook executed on Google Colab on 3 December 2026 (Python 3.13.18, Linux x86_64).
  All numbers in the manuscript come from this run. Package versions are in `requirements.txt`.
- `Olah_Data_Final_DM_Colab_anonim.ipynb`: the same executed notebook without author names, for double-anonymous review.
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
