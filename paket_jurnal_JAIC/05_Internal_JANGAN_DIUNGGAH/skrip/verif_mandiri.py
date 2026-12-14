"""Independent check of the manuscript against raw data and Colab outputs (does not use the builder)."""
import sys, json, csv, re
import numpy as np, pandas as pd, docx
from docx.oxml.ns import qn
DOC, K = sys.argv[1:3]
R = json.load(open(f"{K}/output/hasil.json"))
bad = []
def ok(c, msg):
    print(("  OK      " if c else "  BEDA    ") + msg)
    if not c: bad.append(msg)

Z = {"hulu": "hulu_batutegi", "tengah": "tengah_argoguruh", "hilir": "hilir_sekampung"}
V = ["PRECTOTCORR", "GWETTOP", "T2M_MAX", "T2M_MIN", "WS2M", "PS"]
d = {z: pd.read_csv(f"{K}/data_raw/power_{n}_2015_2025.csv", parse_dates=["date"]).set_index("date") for z, n in Z.items()}
print("== data mentah")
ok(all(len(x) == 4018 and x.index.is_unique for x in d.values()), "4.018 hari unik per titik, total 12.054")
ok(all(x.index[0] == pd.Timestamp("2015-01-01") and x.index[-1] == pd.Timestamp("2025-12-31") for x in d.values()), "periode 1 Jan 2015 - 31 Des 2025")
ok(all(x[V].notna().all().all() and (x[V] != -999).all().all() for x in d.values()), "tidak ada nilai hilang / -999")
ok(all(x.GWETTOP.between(0, 1).all() and (x.T2M_MAX >= x.T2M_MIN).all() and (x.PRECTOTCORR >= 0).all() for x in d.values()), "validasi fisik")
rain = pd.DataFrame({z: d[z].PRECTOTCORR for z in Z}); rmax = rain.max(axis=1)
cls = lambda s: pd.cut(s, [-np.inf, 5, 20, 50, np.inf], right=False, labels=False)
y = cls(rmax.shift(-1)); today = cls(rmax)
idx = rmax.index[6:-1]
y, today, nxt = y[idx].astype(int), today[idx].astype(int), rmax.shift(-1)[idx]
ok(len(idx) == 4011 and str(idx[0].date()) == "2015-01-07" and str(idx[-1].date()) == "2025-12-30", f"4.011 sampel {idx[0].date()}..{idx[-1].date()}")
sp = {"train": idx[idx <= "2022-12-31"], "val": idx[(idx >= "2023-01-01") & (idx <= "2023-12-31")], "test": idx[idx >= "2024-01-01"]}
dist = {k: [int((y[v] == c).sum()) for c in range(4)] for k, v in sp.items()}
ok(dist == R["dist"], f"distribusi kelas dari data mentah = notebook {dist}")
ok(sum(dist[k][3] for k in dist) == 51 and int((nxt[sp['train']] > 100).sum()) == 2 and int((nxt > 100).sum()) == 2, f"kelas 3: 51 hari, >100 mm: {int((nxt>100).sum())} (latih {int((nxt[sp['train']]>100).sum())})")
def met(t, p):
    cm = np.array([[int(((t == i) & (p == j)).sum()) for j in range(4)] for i in range(4)])
    tp = np.diag(cm); P = np.divide(tp, cm.sum(0), out=np.zeros(4), where=cm.sum(0) > 0); Rc = np.divide(tp, cm.sum(1), out=np.zeros(4), where=cm.sum(1) > 0)
    F = np.divide(2 * P * Rc, P + Rc, out=np.zeros(4), where=(P + Rc) > 0)
    return {"acc": tp.sum() / cm.sum(), "macro_f1": F.mean(), "weighted_f1": (F * cm.sum(1)).sum() / cm.sum(), "macro_recall": Rc.mean()}, cm, P, Rc, F
base = {}
for name, pred in (("Baseline mayoritas", lambda v: np.zeros(len(v), int)), ("Baseline persistensi", lambda v: today[v].to_numpy())):
    for s in ("val", "test"):
        m, cm, *_ = met(y[sp[s]].to_numpy(), pred(sp[s]))
        base[(name, s)] = m
        ok(all(abs(m[k] - R["metrics"][name][s][k]) < 1e-9 for k in m), f"{name} {s} dihitung ulang: " + ", ".join(f"{k}={m[k]:.3f}" for k in m))
print("== model (matriks konfusi Colab)")
for mod in ("Random Forest", "XGBoost", "SVM (RBF)"):
    cm = np.array(R["cm"][mod]); t = np.repeat(np.arange(4), cm.sum(1)); p = np.concatenate([np.repeat(np.arange(4), cm[i]) for i in range(4)])
    m, _, P, Rc, F = met(t, p)
    ok(all(abs(m[k] - R["metrics"][mod]["test"][k]) < 1e-9 for k in m) and list(cm.sum(1)) == dist["test"], f"{mod}: metrik uji konsisten dengan matriks konfusi")
    if mod == "XGBoost": XP = (P, Rc, F)

print("== tabel di naskah")
doc = docx.Document(DOC); body = doc.element.body
txt = lambda e: "".join((x.text or "") for x in e.iter(qn("w:t"), qn("m:t")))
tables = [[[txt(c).strip() for c in r.findall(qn("w:tc"))] for r in t.findall(qn("w:tr"))] for t in body.findall(qn("w:tbl"))]
def find(h0, h1=None):
    return next(t for t in tables if t[0][0] == h0 and (h1 is None or t[0][1] == h1))
t1 = find("Variable")
for row, v in zip(t1[1:], V):
    exp = [f"{d[z][v].mean():.2f} ± {d[z][v].std():.2f}" for z in Z]
    ok(row[2:] == exp, f"Tabel 1 {v}: {row[2:]}")
t3 = find("Subset"); N = sum(map(sum, dist.values()))
for row, k in zip(t3[1:], ("train", "val", "test")):
    n = sum(dist[k]); exp = [f"{n:,} ({n/N*100:.1f}%)"] + [f"{x:,} ({x/n*100:.1f}%)" for x in dist[k]]
    ok(row[2:] == exp, f"Tabel 3 {k}")
t4 = find("Model", "Validation accuracy")
csv3 = list(csv.reader(open(f"{K}/output/tabel3_kinerja.csv")))[1:]
names = {"Random Forest": "Random Forest", "XGBoost": "XGBoost", "SVM (RBF)": "SVM (RBF)", "Majority-class baseline": "Baseline mayoritas", "Persistence baseline": "Baseline persistensi"}
for row in t4[1:]:
    c = next((r for r in csv3 if r[0] == names[row[0]]), None)
    if c is None:
        mm = R["metrics"][names[row[0]]]
        c = [None, mm["val"]["acc"], mm["val"]["macro_f1"], mm["test"]["acc"], mm["test"]["macro_f1"], mm["test"]["weighted_f1"], mm["test"]["macro_recall"]]
    ok(all(abs(float(a) - float(b)) <= 0.00051 for a, b in zip(row[1:], c[1:])), f"Tabel 4 {row[0]} {row[1:]}")
t5 = find("Model", "Set")
seed = list(csv.reader(open(f"{K}/output/tabel_kepekaan_seed.csv")))[1:]
for row, c in zip(t5[1:], seed):
    ok(row[0] == c[0] and all(abs(float(a) - float(b)) <= 0.00051 for a, b in zip(row[2:], c[2:])), f"Tabel 5 {row[0]} {row[1]} {row[2:]}")
t6 = find("Class", "Precision")
for i, row in enumerate(t6[1:5]):
    ok(row[1:4] == [f"{XP[0][i]:.2f}", f"{XP[1][i]:.2f}", f"{XP[2][i]:.2f}"] and int(row[4]) == dist["test"][i], f"Tabel 6 kelas {i} {row[1:]}")
ok(t6[5][1:4] == [f"{XP[0].mean():.2f}", f"{XP[1].mean():.2f}", f"{XP[2].mean():.2f}"], f"Tabel 6 rata-rata makro {t6[5][1:]}")

print("== pernyataan lain di teks")
full = "\n".join(txt(p) for p in body.iter(qn("w:p")))
mon = {z: d[z].PRECTOTCORR.groupby(d[z].index.month).mean() for z in Z}
diff = {m: max(mon[z][m] for z in Z) - min(mon[z][m] for z in Z) for m in range(1, 13)}
ok(max(diff, key=diff.get) == 2, f"beda antartitik terbesar di Februari ({diff[2]:.2f})")
for z, (a, b) in (("hulu", (4, 5)), ("tengah", (4, 5)), ("hilir", (2, 3))):
    drops = {m: mon[z][m] - mon[z][m + 1] for m in range(1, 8)}
    ok(max(drops, key=drops.get) == a, f"penurunan paling tajam {z}: bulan {max(drops, key=drops.get)}")
wet = {m: np.mean([mon[z][m] for z in Z]) for m in range(1, 13)}
print("   rata-rata 3 titik per bulan:", {m: round(v, 1) for m, v in wet.items()})
ok([int((d[z].PRECTOTCORR >= 50).sum()) for z in Z] == [30, 32, 17], "hari >= 50 mm: 30, 32, 17")
ok([round(d[z].PRECTOTCORR.max(), 2) for z in Z] == [96.71, 118.12, 97.96], "maksimum harian")
ident = {}
for v in V:
    ident[v] = [float((d[a][v].to_numpy() == d[b][v].to_numpy()).mean() * 100) for a, b in (("hulu", "tengah"), ("hulu", "hilir"), ("tengah", "hilir"))]
ok(f"{min(ident['PRECTOTCORR']):.1f}–{max(ident['PRECTOTCORR']):.1f}%" in full and f"{max(max(v) for v in ident.values()):.1f}%" in full, f"hari identik: hujan {min(ident['PRECTOTCORR']):.1f}-{max(ident['PRECTOTCORR']):.1f}%, maks {max(max(v) for v in ident.values()):.1f}%")
ok(abs((5.2555 - 5.25) * 110.6 - 0.6) < 0.05, "titik hulu 0,6 km dari batas sel")
for z in Z:
    la, lo = d[z].lat.iloc[0], d[z].lon.iloc[0]
    print(f"   sel {z}: pusat ({round(la/0.5)*0.5}, {round(lo/0.625)*0.625})")
imp = pd.read_csv(f"{K}/output/permutation_importance.csv")
ok(int((imp['mean'] > 0).sum()) == 5 and len(imp) == 24 and imp.fitur.iloc[0] == "doy_cos", "5 dari 24 fitur positif")
S = json.load(open(f"{K}/output/kepekaan_seed_ringkasan.json"))
ok(S["xgb_lebih_tinggi_dari_rf_validasi"] == 15 and S["xgb_di_atas_persistensi_uji"] == 13 and S["rf_di_atas_persistensi_uji"] == 30 and S["rf_lebih_tinggi_dari_xgb_uji"] == 30, f"seed: {S}")
ok(abs(S["baseline_persistensi_uji"] - base[("Baseline persistensi", "test")]["macro_f1"]) < 1e-9, "baseline persistensi seed = hitungan ulang")
print("\nBEDA:", len(bad))
