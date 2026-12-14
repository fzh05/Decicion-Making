"""Build the English JAIC manuscript on top of the official JAIC template.

Usage:
  python jaic_bangun.py <template.docx> <result_dir> <figure_dir> <jmsk_manuscript.docx> <out.docx>

<result_dir> holds data_raw/, output/ and hasil.json (or output/hasil.json, as in hasil_colab.zip).
All result numbers are read from those files. Sentences that make a qualitative claim are guarded by
check(): if new results (for example from Google Colab) contradict a claim, the build stops and lists it.
The equations are copied from the earlier manuscript."""
import sys, re, os, json, csv, copy
import numpy as np
import pandas as pd
import docx
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Inches
from docx.text.paragraph import Paragraph

TPL, RUN, FIG, JMSK, OUT = sys.argv[1:6]
ANON = sys.argv[6:7] == ["anon"]   # copy for double-anonymous review

# ============================================================ results
def first(*paths):
    for p in paths:
        if os.path.exists(p):
            return p
    raise FileNotFoundError(paths)

R = json.load(open(first(f"{RUN}/hasil.json", f"{RUN}/output/hasil.json")))
O = f"{RUN}/output"
S = json.load(open(f"{O}/kepekaan_seed_ringkasan.json"))
SEED = {(r["Model"], r["Data"]): r for r in csv.DictReader(open(f"{O}/tabel_kepekaan_seed.csv"))}
IMP = pd.read_csv(f"{O}/permutation_importance.csv")
DATA_DIR = first(f"{RUN}/data_raw", os.path.join(os.path.dirname(RUN.rstrip('/')), "data_raw"))
RAW = {z: pd.read_csv(f"{DATA_DIR}/power_{n}_2015_2025.csv", parse_dates=["date"]) for z, n in
       (("hulu", "hulu_batutegi"), ("tengah", "tengah_argoguruh"), ("hilir", "hilir_sekampung"))}
ZONES = ("hulu", "tengah", "hilir")
RF, XGB, SVM, MAJ, PER = "Random Forest", "XGBoost", "SVM (RBF)", "Baseline mayoritas", "Baseline persistensi"
M, CM, REP, DIST, DESC = R["metrics"], R["cm"], R["report"], R["dist"], R["desc"]

failed = []
def check(cond, claim):
    if not cond:
        failed.append(claim)

def f3(x): return f"{x:.3f}"
def f2(x): return f"{x:.2f}"
def f1(x):  # round half up (36.25 -> 36.3); format() would round half to even
    from decimal import Decimal, ROUND_HALF_UP
    return str(Decimal(f"{x:.10f}").quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
def f4(x): return f"{x:.4f}".replace("-", "−")
def n_(x): return f"{x:,}"
WORD = {0: "none", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}
def w(n): return WORD.get(n, str(n))
def of30(n): return "all 30" if n == 30 else f"{n} of the 30"

m = lambda mod, sp, k="macro_f1": M[mod][sp][k]
N = {sp: sum(DIST[sp]) for sp in DIST}
NTOT = sum(N.values())
support = [sum(r) for r in CM[RF]]
heavy_test = DIST["test"][3]
heavy_all = sum(DIST[s][3] for s in DIST)
seed_x = S["xgb_lebih_tinggi_dari_rf_validasi"]
seed_rf = S["rf_lebih_tinggi_dari_xgb_uji"]
seed_rfp = S["rf_di_atas_persistensi_uji"]
seed_xp = S["xgb_di_atas_persistensi_uji"]
margin = m(XGB, "val") - m(RF, "val")

# ---- claims that the wording depends on
check(R["best"] == XGB, "XGBoost is the model selected on validation macro-F1")
check(m(XGB, "val") > m(RF, "val") > m(SVM, "val"), "validation macro-F1: XGBoost > RF > SVM")
check(0.005 <= margin < 0.03, "XGBoost's validation margin over RF is small")
check(all(m(RF, "test", k) > m(XGB, "test", k) for k in ("acc", "macro_f1", "weighted_f1", "macro_recall")), "RF beats XGBoost on all test metrics")
check(all(m(SVM, sp, k) < min(m(RF, sp, k), m(XGB, sp, k)) for sp in ("val", "test") for k in ("acc", "macro_f1")), "SVM lowest accuracy and macro-F1")
check(m(XGB, "test", "acc") > m(MAJ, "test", "acc"), "XGBoost accuracy above majority baseline")
check(1.8 <= m(XGB, "test") / m(MAJ, "test") <= 2.2, "XGBoost macro-F1 about twice the majority baseline")
check(0 < m(XGB, "test") - m(PER, "test") < 0.01 and m(XGB, "test", "acc") < m(PER, "test", "acc"), "XGBoost marginally above persistence in macro-F1 and below it in accuracy")
check(m(SVM, "test") < m(PER, "test") and m(SVM, "test", "acc") < m(PER, "test", "acc"), "SVM below persistence on both measures")
check(seed_xp < 15, "XGBoost above persistence for fewer than half of the seeds")
check(m(SVM, "test") < m(XGB, "test"), "SVM below XGBoost on test macro-F1")
check(m(RF, "test") > m(PER, "test") and m(RF, "test", "acc") > m(PER, "test", "acc"), "RF above persistence on test")
check(seed_x <= 20, "XGBoost does not consistently beat RF on validation across seeds")
check(seed_rf >= 25 and seed_rfp >= 25, "RF consistently above XGBoost and persistence on test across seeds")
check(heavy_all == 51 and DIST["train"][3] == 38 and heavy_test == 7, "heavy-class counts")
check(all(CM[k][3][3] == 0 for k in (RF, XGB, SVM)), "no model detects any heavy-rain test day")
xrep = [REP[XGB][str(i)]["f1-score"] for i in range(4)]
check(xrep[0] > 0.65 and 0.4 <= xrep[1] < 0.6 and xrep[2] < 0.35 and xrep[3] == 0, "XGBoost per-class pattern (good, weak-moderate, poor, none)")
check(REP[XGB]["3"]["precision"] == 0 and REP[XGB]["3"]["recall"] == 0, "XGBoost class-3 precision and recall zero")
for sp in ("val",):
    check(m(SVM, "val", "acc") - 0.06 < m(MAJ, "val", "acc") < m(RF, "val", "acc") + 0.02, "validation accuracy is around the majority share")
check(max(abs(m(k, "val") - m(k, "test")) for k in (RF, XGB)) < 0.05, "macro-F1 relatively stable between periods")
check(abs(m(RF, "val") - m(SVM, "val")) < 0.002, "RF and SVM practically equal on validation macro-F1")
check(max(m(k, "val") for k in (RF, XGB, SVM)) - min(m(k, "val") for k in (RF, XGB, SVM)) < 0.02, "validation differences among models small")
check(m(RF, "test") - max(m(XGB, "test"), m(SVM, "test")) > 0.02, "only RF clearly separated on test")

# ---- confusion-matrix facts
def cmf(k):
    a = np.array(CM[k]); n = int(a.sum()); diag = int(np.trace(a)); wrong = n - diag
    adj = int(sum(a[i, j] for i in range(4) for j in range(4) if abs(i - j) == 1))
    return a, n, diag, wrong, adj

def diag_sum(a): return " + ".join(str(a[i, i]) for i in range(4))

arf, nrf, drf, wrf, jrf = cmf(RF)
ax_, nx, dx, wx, jx = cmf(XGB)
asv, nsv, dsv, wsv, jsv = cmf(SVM)
for a, k in ((arf, "RF"), (ax_, "XGBoost")):
    check(a[0, 1] == max(a[i, j] for i in range(4) for j in range(4) if i != j), f"{k}: largest error is class 0 predicted as 1")
check(arf[1, 0] == sorted((arf[i, j] for i in range(4) for j in range(4) if i != j), reverse=True)[1], "RF: second largest error is 1 predicted as 0")
check(jsv / wsv < min(jrf / wrf, jx / wx), "SVM has the lowest share of adjacent errors")
check(asv[:, 2].sum() > support[2] and asv[:, 3].sum() > support[3], "SVM over-predicts higher classes")
check(asv[2, 2] > max(arf[2, 2], ax_[2, 2]), "SVM has the highest moderate-class recall")
for a, k in ((arf, "RF"), (ax_, "XGBoost"), (asv, "SVM")):
    offd = sorted((int(a[i, i]) for i in range(3)), reverse=True)
    check(a[0, 0] == a.max() and a[1, 1] == np.sort(a.ravel())[-2], f"{k}: largest cells are 0->0 then 1->1")
    check(a[3, 0] == 0 and a[3, 3] == 0 and a[:, 3][3] == 0, f"{k}: heavy days predicted only as classes 1 and 2")
    check(a[3, 1] > 0 and a[3, 2] > 0, f"{k}: heavy days split between classes 1 and 2")

def class3_preds(a):
    parts = [(int(a[i, 3]), i) for i in range(3) if a[i, 3] > 0]
    return int(a[:, 3].sum()), parts

n3rf, p3rf = class3_preds(arf)
n3x, p3x = class3_preds(ax_)
check(p3rf == [(2, 1)], "RF class-3 predictions: two, both light days")
check(p3x == [(1, 0), (2, 1), (1, 2)], "XGBoost class-3 predictions: one none/very light, two light, one moderate")

# ---- importance facts
top = IMP.head(15)
above = [r.fitur for r in top.itertuples() if r.mean > r.std] if False else [f for f, mu, sd in top[["fitur", "mean", "std"]].itertuples(index=False) if mu > sd]
rest = IMP.iloc[15:]
above = [f for f, mu, sd in IMP[["fitur", "mean", "std"]].itertuples(index=False) if mu > sd]
positive = list(IMP[IMP["mean"] > 0].itertuples(index=False))
n_neg = int((IMP["mean"] < 0).sum())
check(len(IMP) == 24 and len(positive) == 5 and n_neg == 19, "five features with positive and 19 with negative mean importance")
check(IMP["mean"].max() < 0.013, "largest importance only about 0.012")
check(above == ["doy_cos", "rain_max_lag2"], f"features with mean > SD are {above}")
check((IMP["mean"] <= IMP["std"]).mean() > 0.5, "most features have SD >= mean")
worst = list(IMP.sort_values("mean").head(4)["fitur"])
check(worst[0] == "tmin_mean" and -IMP.set_index("fitur").loc["tmin_mean", "mean"] > 3 * IMP.set_index("fitur").loc["tmin_mean", "std"], "tmin_mean clearly the most negative")

def en(name):
    return name.replace("hulu", "upstream").replace("tengah", "middle").replace("hilir", "downstream")

# ---- data facts (independent of the models)
BUL = R["bulanan"]
check([round(BUL[z][0], 1) for z in ("hulu", "tengah")] == [10.7, 9.9] and round(BUL["hilir"][1], 1) == 12.7, "monthly peaks")
check(all(int(np.argmin(BUL[z])) == 7 for z in ZONES), "minimum in August")
wet = {mo for mo in range(12) if np.mean([BUL[z][mo] for z in ZONES]) >= 5}
check(wet == {10, 11, 0, 1, 2, 3}, "months averaging at least 5 mm/day are November-April")
check(all(BUL["tengah"][i] < BUL["hulu"][i] for i in range(12) if i != 3) and abs(BUL["tengah"][3] - BUL["hulu"][3]) < 0.05, "middle slightly below upstream except April")
ge50 = {z: int((RAW[z].PRECTOTCORR >= 50).sum()) for z in ZONES}
edges = np.linspace(0, max(d.PRECTOTCORR.max() for d in RAW.values()), 41)
H = {z: np.histogram(RAW[z].PRECTOTCORR, bins=edges)[0] for z in ZONES}
low = [H[z][0] for z in ZONES]
check(1850 <= min(low) and max(low) <= 2450, "smallest-bin frequency about 1,900-2,400")
check(int(np.argmax(low)) == 1, "middle point has the most days in the smallest bin")
check(all(H["hilir"][i] == max(H[z][i] for z in ZONES) for i in range(1, 7)), "downstream most frequent from about 3 to 21 mm")
ident = R["identik"]
rain_ident = list(ident["PRECTOTCORR"].values())
max_ident = max(x for d in ident.values() for x in d.values())
check(ident["GWETTOP"]["hulu=tengah"] == max_ident, "largest identical share is soil wetness upstream vs middle")
rows_all = sum(len(d) for d in RAW.values())
check(all(len(d) == 4018 for d in RAW.values()), "4,018 days per point")

# ---- environment
env = R["env"]
osname = "macOS (arm64)" if env["machine"] == "arm64" else f"Google Colab (Linux, {env['machine']})"
pyver = ".".join(env["python"].split(".")[:2])

# ============================================================ references (IEEE); *...* = italic
REFS = {
 "abiola": "O. L. Abiola, O. S. Abayomi, A. O. Olugbenga, O. T. Omoyeni, and A. A. Ademola, “Daily rainfall prediction in Lagos using logistic regression, random forest, and support vector machine with web development,” *African Scientific Reports*, vol. 5, no. 3, p. 541, 2026, doi: 10.46481/asr.2026.5.3.541.",
 "bmkg": "Badan Meteorologi, Klimatologi, dan Geofisika, *Peraturan BMKG Nomor 9 Tahun 2010 tentang Prosedur Standar Operasional Pelaksanaan Peringatan Dini, Pelaporan, dan Diseminasi Informasi Cuaca Ekstrim* (revoked by Peraturan BMKG Nomor 9 Tahun 2022). Jakarta, 2010. Accessed: Dec. 2, 2026. [Online]. Available: https://pasal.id/peraturan/perban/peraturan-bmkg-no-9-tahun-2010",
 "breiman": "L. Breiman, “Random forests,” *Mach. Learn.*, vol. 45, no. 1, pp. 5–32, 2001, doi: 10.1023/A:1010933404324.",
 "chawla": "N. V. Chawla, K. W. Bowyer, L. O. Hall, and W. P. Kegelmeyer, “SMOTE: Synthetic minority over-sampling technique,” *J. Artif. Intell. Res.*, vol. 16, pp. 321–357, 2002, doi: 10.1613/jair.953.",
 "chen": "T. Chen and C. Guestrin, “XGBoost: A scalable tree boosting system,” in *Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining*, 2016, pp. 785–794, doi: 10.1145/2939672.2939785.",
 "cortes": "C. Cortes and V. Vapnik, “Support-vector networks,” *Mach. Learn.*, vol. 20, no. 3, pp. 273–297, 1995, doi: 10.1007/BF00994018.",
 "darman": "L. P. Darman, Januhariadi, M. P. Yudha, and Aslan, “Assessment of NASA POWER reanalysis products as data resources alternative for weather monitoring in West Sumbawa, Indonesia,” *E3S Web Conf.*, vol. 485, p. 06006, 2024, doi: 10.1051/e3sconf/202448506006.",
 "dharmayasa": "I. G. N. P. Dharmayasa, C. A. Simatupang, and D. M. Sinaga, “NASA Power’s: An alternative rainfall data resources for hydrology research and planning activities in Bali Island, Indonesia,” *J. Infrastruct. Plan. Eng.*, vol. 1, no. 1, pp. 1–7, 2022, doi: 10.22225/jipe.1.1.2022.1-7.",
 "fiola": "E. Fiola, R. Neliyana, T. Y. R. N. Rohmah, M. S. Wisnubroto, and F. Farid, “Product quality classification based on machine learning in the quality control system of the laser metal deposition process,” *Telcomatics*, vol. 10, no. 2, pp. 110–118, 2025, doi: 10.37253/telcomatics.v10i2.11432.",
 "gelaro": "R. Gelaro *et al.*, “The Modern-Era Retrospective Analysis for Research and Applications, Version 2 (MERRA-2),” *J. Clim.*, vol. 30, no. 14, pp. 5419–5454, 2017, doi: 10.1175/JCLI-D-16-0758.1.",
 "he": "H. He and E. A. Garcia, “Learning from imbalanced data,” *IEEE Trans. Knowl. Data Eng.*, vol. 21, no. 9, pp. 1263–1284, 2009, doi: 10.1109/TKDE.2008.239.",
 "hidayat": "R. Hidayat, “Analyzing the performance of machine learning architectures in predicting Padang’s precipitation,” *Inferensi*, vol. 9, no. 1, pp. 41–52, 2026, doi: 10.12962/j27213862.v9i1.9455.",
 "mashuri": "Mashuri, M. G. I. Mardika, and M. J. R. Fiqri, “Studi persebaran banjir menggunakan software HEC-RAS 2D v6.2 hulu DAS Way Sekampung (studi kasus: Sungai Way Mincang),” *Paduraksa: J. Tek. Sipil Univ. Warmadewa*, vol. 12, no. 1, pp. 97–105, 2023, doi: 10.22225/pd.12.1.6105.97-105.",
 "pedregosa": "F. Pedregosa *et al.*, “Scikit-learn: Machine learning in Python,” *J. Mach. Learn. Res.*, vol. 12, pp. 2825–2830, 2011.",
 "ramadani": "A. A. M. Ramadani and D. Wijayanto, “Classification of daily rainfall using XGBoost on imbalanced data in the Special Region of Yogyakarta,” *J. Teknoif Tek. Inform. Inst. Teknol. Padang*, vol. 14, no. 1, pp. 59–67, 2026, doi: 10.21063/jtif.2026.V14.1.59-67.",
 "sokolova": "M. Sokolova and G. Lapalme, “A systematic analysis of performance measures for classification tasks,” *Inf. Process. Manag.*, vol. 45, no. 4, pp. 427–437, 2009, doi: 10.1016/j.ipm.2009.03.002.",
 "syaputra": "H. D. Syaputra, M. S. Wisnubroto, F. Farid, H. S. Ramadhan, and D. R. Luthfi, “Penerapan metode ensemble learning untuk prediksi churn customer pada layanan telekomunikasi,” *J. RESTIKOM: Riset Tek. Inform. dan Komput.*, vol. 8, no. 1, pp. 515–525, 2026, doi: 10.52005/vj4thk71.",
 "wasono": "A. Wasono, Y. K. Sari, S. Sangkawati, and H. Nugroho, “Analisis debit banjir berdasarkan data curah hujan pada DAS Sekampung menggunakan pemodelan HEC-HMS,” *Agregat*, vol. 7, no. 2, pp. 686–692, 2022.",
}
order = []
def cite(keys):
    out = []
    for k in keys.split(","):
        assert k in REFS, k
        if k not in order:
            order.append(k)
        out.append(f"[{order.index(k) + 1}]")
    return ", ".join(out)

# ============================================================ XML helpers
tpl = docx.Document(TPL)
body = tpl.element.body
K = list(body.iterchildren())
sectPr = K[-1]
assert sectPr.tag == qn("w:sectPr")

def el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn("w:" + k), str(v))
    return e

def pPr_of(i):
    x = K[i].find(qn("w:pPr"))
    return copy.deepcopy(x) if x is not None else el("w:pPr")

def run(text, rPr=None, italic=False, vert=None):
    r = el("w:r")
    rp = copy.deepcopy(rPr) if rPr is not None else el("w:rPr")
    if italic:
        rp.append(el("w:i")); rp.append(el("w:iCs"))
    if vert:
        rp.append(el("w:vertAlign", val=vert))
    if len(rp):
        r.append(rp)
    for i, part in enumerate(text.split("\t")):
        if i:
            r.append(el("w:tab"))
        if part:
            t = el("w:t"); t.text = part; t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            r.append(t)
    return r

TOKEN = re.compile(r"(~\{[^}]*\}|\^\{[^}]*\}|\{[a-z,]+\}|\*[^*]+\*)")
def rich(text, rPr=None):
    out = []
    for tok in TOKEN.split(text):
        if not tok:
            continue
        if tok.startswith("~{"):
            out.append(run(tok[2:-1], rPr, vert="subscript"))
        elif tok.startswith("^{"):
            out.append(run(tok[2:-1], rPr, vert="superscript"))
        elif re.fullmatch(r"\{[a-z,]+\}", tok):
            out.append(run(cite(tok[1:-1]), rPr))
        elif len(tok) > 2 and tok.startswith("*") and tok.endswith("*"):
            out.append(run(tok[1:-1], rPr, italic=True))
        else:
            out.append(run(tok, rPr))
    return out

def para(pPr, text="", rPr=None):
    p = el("w:p")
    if pPr is not None:
        p.append(pPr)
    for r in rich(text, rPr):
        p.append(r)
    return p

def keep_next(pPr):
    if pPr.find(qn("w:keepNext")) is None:
        k = el("w:keepNext")
        st = pPr.find(qn("w:pStyle"))
        if st is not None:
            st.addnext(k)
        else:
            pPr.insert(0, k)
    return pPr

def set_spacing(pPr, **kw):
    s = pPr.find(qn("w:spacing"))
    if s is None:
        s = el("w:spacing")
        anchor = next((c for c in pPr if c.tag in (qn("w:ind"), qn("w:jc"), qn("w:rPr"))), None)
        if anchor is not None:
            anchor.addprevious(s)
        else:
            pPr.append(s)
    for k, v in kw.items():
        s.set(qn("w:" + k), str(v))
    return pPr

new = []   # body blocks to append, in reading order
def P(text, indent=True):
    pp = pPr_of(10)
    if not indent:
        ind = pp.find(qn("w:ind")); pp.remove(ind)
    new.append(para(pp, text))

def H1(text):
    if new:
        blank()
    new.append(para(pPr_of(9), text))

def H1u(text):
    blank()
    new.append(para(pPr_of(47), text))

H2_R = K[32].find(qn("w:r") + "/" + qn("w:rPr"))
def H2(num, text):
    new.append(para(pPr_of(32), f"{num}.\t{text}", H2_R))

def blank():
    new.append(el("w:p"))

FIG_CAP_R = K[20].findall(qn("w:r"))[0].find(qn("w:rPr"))
def figure(file, width, number, caption):
    pp = el("w:pPr"); keep_next(pp); set_spacing(pp, before=120); pp.append(el("w:jc", val="center"))
    p = el("w:p"); p.append(pp)
    Paragraph(p, tpl._body).add_run().add_picture(f"{FIG}/{file}.png", width=Inches(width))
    new.append(p)
    cp = pPr_of(20); set_spacing(cp, before=60, after=160); cp.insert(0, el("w:keepLines"))
    new.append(para(cp, f"Figure {number}. {caption}", FIG_CAP_R))

TAB_CAP_R = K[21].find(qn("w:r") + "/" + qn("w:rPr"))
T1 = K[22]
CELL_R = T1.findall(qn("w:tr"))[0].find(qn("w:tc")).find(qn("w:p")).find(qn("w:r")).find(qn("w:rPr"))
def table(number, caption, rows, widths, left=(0,), bold_rows=()):
    cp = pPr_of(21); keep_next(cp); set_spacing(cp, before=120, after=60); cp.insert(0, el("w:keepLines"))
    new.append(para(cp, f"Table {number}. {caption}", TAB_CAP_R))
    t = el("w:tbl")
    t.append(copy.deepcopy(T1.find(qn("w:tblPr"))))
    g = el("w:tblGrid")
    for x in widths:
        g.append(el("w:gridCol", w=x))
    t.append(g)
    for i, row in enumerate(rows):
        assert len(row) == len(widths)
        tr = el("w:tr"); trp = el("w:trPr"); trp.append(el("w:cantSplit"))
        if i == 0:
            trp.append(el("w:tblHeader"))
        trp.append(el("w:jc", val="center")); tr.append(trp)
        for j, val in enumerate(row):
            tc = el("w:tc"); tcp = el("w:tcPr"); tcp.append(el("w:tcW", w=widths[j], type="dxa"))
            b = el("w:tcBorders")
            if i in (0, 1):
                b.append(el("w:top", val="single", sz=4, space=0, color="auto"))
            if i == 0 or i == len(rows) - 1:
                b.append(el("w:bottom", val="single", sz=4, space=0, color="auto"))
            if len(b):
                tcp.append(b)
            tcp.append(el("w:vAlign", val="center")); tc.append(tcp)
            pp = el("w:pPr")
            if i < len(rows) - 1:
                pp.append(el("w:keepNext"))
            pp.append(el("w:jc", val="left" if j in left else "center"))
            rp = copy.deepcopy(CELL_R)
            if i == 0 or i in bold_rows:
                rp.insert(1, el("w:b"))
            tc.append(para(pp, val, rp)); tr.append(tc)
        t.append(tr)
    new.append(t)
    sp = el("w:pPr"); set_spacing(sp, after=60); new.append(para(sp))

jm = docx.Document(JMSK)
MATH = [copy.deepcopy(o) for o in jm.element.body.iter(qn("m:oMath"))]
assert len(MATH) == 2
for t in MATH[0].iter(qn("m:t")):
    t.text = t.text.replace("0,9", "0.9")
def equation(i, number):
    pp = el("w:pPr"); tabs = el("w:tabs")
    tabs.append(el("w:tab", val="center", pos=4253)); tabs.append(el("w:tab", val="right", pos=8505))
    pp.append(tabs); set_spacing(pp, before=120, after=120); pp.append(el("w:jc", val="left"))
    p = el("w:p"); p.append(pp); p.append(run("\t")); p.append(MATH[i]); p.append(run(f"\t({number})"))
    new.append(p)

# ============================================================ front matter
TITLE = "Next-Day Rainfall Intensity Classification in the Way Sekampung Watershed"
sdt = K[0].find(qn("w:sdtContent"))
tp = sdt.findall(qn("w:p"))
for r in tp[0].findall(qn("w:r")):
    tp[0].remove(r)
tp[0].append(run(TITLE))
for p in tp[1:]:
    sdt.remove(p)

def reset(p, pieces):
    for c in list(p):
        if c.tag != qn("w:pPr"):
            p.remove(c)
    for c in pieces:
        p.append(c)

arp = K[2].findall(qn("w:r"))[0].find(qn("w:rPr"))
authors = [("Afifah Fauziah", "1"), (", Nadia Faraj Alyafaatin Simbolon", "1"), (", M. Syamsuddin Wisnubroto", "1*"), (", Indah Suciati", "1")]  # satu afiliasi (suntingan pengguna 8 Des 2026)
reset(K[2], [x for name, s in authors for x in (run(name, arp), run(s, arp, vert="superscript"))])
afr = K[3].findall(qn("w:r"))[1].find(qn("w:rPr"))
afr = copy.deepcopy(afr); afr.append(el("w:sz", val="18")); afr.append(el("w:szCs", val="18"))  # 9 pt sesuai label template
reset(K[3], [run("1", afr, vert="superscript"), run("Data Science Study Program, Faculty of Science, Institut Teknologi Sumatera, Indonesia", afr)])
body.remove(K[4])
if ANON:
    reset(K[2], [run("Authors and affiliations removed for double-anonymous review", arp)])
    body.remove(K[3])

ABSTRACT = (
 "Daily rainfall prediction supports hydrometeorological risk mitigation in the Way Sekampung Watershed, Lampung, Indonesia. "
 "This study compares Random Forest (RF), Extreme Gradient Boosting (XGBoost), and Support Vector Machine (SVM) for classifying next-day rainfall into four intensity classes, with heavy rain defined as at least 50 mm/day. "
 "Daily NASA Prediction of Worldwide Energy Resources (POWER) data (2015–2025) from three grid points were converted into 24 features. "
 "The data were split chronologically (training 2015–2022, validation 2023, test 2024–2025), class imbalance was handled by class weighting, and the model was selected by validation macro-F1. "
 f"XGBoost was selected ({f3(m(XGB,'val'))}), above RF ({f3(m(RF,'val'))}) and SVM ({f3(m(SVM,'val'))}); however, across 30 random seeds it exceeded RF in only {seed_x} runs, so the selection is unstable. "
 f"On the test set, RF reached an accuracy of {f3(m(RF,'test','acc'))} and a macro-F1 of {f3(m(RF,'test'))}, XGBoost {f3(m(XGB,'test','acc'))} and {f3(m(XGB,'test'))}, and SVM {f3(m(SVM,'test','acc'))} and {f3(m(SVM,'test'))}. "
 f"XGBoost’s macro-F1 was about twice that of a majority-class baseline ({f3(m(MAJ,'test'))}) but only marginally above that of a persistence baseline ({f3(m(PER,'test'))}), with lower accuracy; only RF exceeded persistence on both measures. "
 f"None of the {w(heavy_test)} heavy-rain test days was detected. These results offer only a preliminary basis for early warning.")
KEYWORDS = ["Class Imbalance", "NASA POWER", "Persistence Baseline", "Random Forest", "Support Vector Machine", "XGBoost"]

info = K[7]
cell = lambda r, c: info.findall(qn("w:tr"))[r].findall(qn("w:tc"))[c]
def retext(p, text):
    rp = next((r.find(qn("w:rPr")) for r in p.findall(qn("w:r")) if r.find(qn("w:t")) is not None), None)
    rp = copy.deepcopy(rp) if rp is not None else None
    for c in list(p):
        if c.tag != qn("w:pPr"):
            p.remove(c)
    p.append(run(text, rp))

retext(cell(1, 2).findall(qn("w:p"))[0], ABSTRACT)
kp = cell(2, 0).findall(qn("w:p"))
proto = kp[1]
for p in kp[1:]:
    cell(2, 0).remove(p)
for kw in KEYWORDS:
    q = copy.deepcopy(proto); retext(q, kw); cell(2, 0).append(q)
cp_ = cell(3, 0).findall(qn("w:p"))
for p, t in zip(cp_[1:5], ["M. Syamsuddin Wisnubroto,",
                           "Data Science Study Program, Faculty of Science, Institut Teknologi Sumatera, Lampung, Indonesia",
                           "Jl. Terusan Ryacudu, Way Huwi, Jati Agung, Lampung Selatan, Lampung 35365, Indonesia",
                           "Email: syamsuddin.wisnubroto@sd.itera.ac.id"]):
    retext(p, t)
for p in cp_[5:]:
    cell(3, 0).remove(p)
if ANON:
    retext(cp_[1], "Removed for double-anonymous review")
    for p in cp_[2:5]:
        cell(3, 0).remove(p)

# ============================================================ 1. INTRODUCTION
H1("INTRODUCTION")
P("Rainfall is one of the most influential hydrological variables for agriculture, water resource management, and disaster risk reduction {abiola}. Daily rainfall is difficult to predict because it results from non-linear interactions among thermodynamic processes, atmospheric circulation, and local conditions {hidayat}. Machine learning (ML) offers an alternative to physics-based approaches because it is computationally efficient, can be adapted to the characteristics of local data, and is able to capture non-linear relationships among meteorological variables {hidayat}.")
P("The Way Sekampung Watershed is one of the main watersheds in Lampung Province, Indonesia. Flood control in this watershed relies, among other measures, on the cascade of the Batutegi, Way Sekampung, and Margatiga dams {wasono}. Existing studies in the area, such as the analysis of flood discharge in each subwatershed using HEC-HMS {wasono} and two-dimensional flood inundation modeling with HEC-RAS for the Way Mincang River in the upper part of the watershed {mashuri}, are mainly hydrological and hydraulic modeling studies and have not used ML to predict rainfall as a flood trigger.")
P("ML-based rainfall prediction has been widely studied. Abiola *et al.* {abiola} compared logistic regression, Random Forest (RF), and Support Vector Machine (SVM) for binary daily rainfall prediction in Lagos using 8,314 observations over 22 years and reported RF as the best model (accuracy 76.28%; area under the receiver operating characteristic curve 0.8454), with a chronological data split and decision-threshold adjustment. In Indonesia, Hidayat {hidayat} compared logistic regression, RF, and Extreme Gradient Boosting (XGBoost) for next-day rainfall prediction in Padang using 2019–2024 station data of the Indonesian Agency for Meteorology, Climatology, and Geophysics (BMKG) with a binary target; RF produced the highest accuracy (85%). Ramadani and Wijayanto {ramadani} applied XGBoost to classify daily rainfall into three classes in the Special Region of Yogyakarta using data for 2000–2025 from the Prediction of Worldwide Energy Resources (POWER) project of the National Aeronautics and Space Administration (NASA); the accuracy reached 0.82, but the F1-scores of the moderate and heavy classes were only 0.22 and 0.07 because of class imbalance, a well-known difficulty in learning from data {he}. In general, these studies model rainfall occurrence as a binary variable, use a single algorithm, or rely on station data.")
P("Meanwhile, NASA POWER data have been evaluated as an alternative rainfall data source in Indonesia. On Bali Island, daily NASA POWER rainfall showed a high correlation (*r* > 0.7) with station observations, although its average tended to be lower {dharmayasa}. An evaluation in West Sumbawa also showed relatively high agreement with station data for temperature, rainfall, and wind speed {darman}. To the authors’ knowledge, the use of NASA POWER as input for next-day rainfall intensity classification, with a comparison of several algorithms, has not been reported for the Way Sekampung Watershed.")
P("Accordingly, this study aims to (i) build a four-class classification of next-day (*t*+1) rainfall intensity based on daily intensity thresholds in the Way Sekampung Watershed; (ii) compare the performance of RF, XGBoost, and SVM with chronological validation; and (iii) identify the limitations of the models, particularly for extreme rainfall classes.")

# ============================================================ 2. METHOD
H1("METHOD")
P("The research flow is shown in Figure 1, and all analysis steps were executed in a single Python notebook. The steps are NASA POWER data collection, data cleaning, engineering of 24 features, construction of the next-day rainfall class target, chronological data splitting, training of three models, evaluation on the validation set for model selection, final evaluation on the test set, feature importance analysis, and a sensitivity check with respect to model randomness.")
figure("Figure_1_research_flow", 5.4, 1, "Research flow of next-day rainfall intensity classification in the Way Sekampung Watershed")
P("As shown in Figure 1, the three models were trained on the same training set, the validation set was used only to compare the models and select one of them, and the test set was used only for the final evaluation. Hence, the test data did not influence model selection, and the chronological split prevents information from the future from leaking into the training data.")
H2("2.1", "Study Area and Data")
P("The study area is the Way Sekampung Watershed, Lampung Province. Daily data were downloaded from the NASA POWER daily point data service (agroclimatology community) for 1 January 2015 to 31 December 2025 at three grid points representing the upstream zone (Batutegi Dam, Tanggamus Regency; −5.255°, 104.781°), the middle zone (Argoguruh area, Pesawaran Regency; −5.16°, 105.11°), and the downstream zone (lower Sekampung area, East Lampung Regency; −5.45°, 105.60°). The dam coordinates and regency locations were checked with OpenStreetMap. Each point comprises 4,018 days, giving " + n_(rows_all) + " rows in total. The meteorological variables of NASA POWER are derived from the Modern-Era Retrospective Analysis for Research and Applications, Version 2 (MERRA-2) {gelaro} and were obtained on its 0.5° × 0.625° grid. The three points and the grid cells containing them are shown in Figure 2.")
figure("Figure_2_grid_points", 3.9, 2, "Locations of the three data points (markers) and the NASA POWER 0.5° × 0.625° grid cells containing them (shaded; + marks the cell center). Dam coordinates and regency locations: © OpenStreetMap contributors.")
P("Figure 2 shows that the upstream point is the westernmost, the middle point lies to its northeast, and the downstream point is the easternmost and southernmost. Based on their coordinates (latitude rounded to multiples of 0.5° and longitude to multiples of 0.625°), the three points fall in three different grid cells, centered at (−5.5°, 105.000°) for the upstream point, (−5.0°, 105.000°) for the middle point, and (−5.5°, 105.625°) for the downstream point. This is consistent with the daily values almost always differing between points (Section 2.2). The upstream point lies close to a cell boundary (latitude −5.25°), so its data represent the average of the cell south of that boundary.")
P("The variables used are corrected precipitation (PRECTOTCORR), surface soil wetness (GWETTOP), maximum temperature (T2M_MAX), minimum temperature (T2M_MIN), wind speed at 2 m (WS2M), and surface pressure (PS). The IMERG_PRECTOT variable was not used because all of its values were empty at these points. Descriptive statistics are given in Table 1.")
rows = [["Variable", "Unit", "Upstream", "Middle", "Downstream"]]
for var, label, unit in (("PRECTOTCORR", "Precipitation (PRECTOTCORR)", "mm/day"), ("GWETTOP", "Soil wetness (GWETTOP)", "0–1"),
                         ("T2M_MAX", "Maximum temperature (T2M_MAX)", "°C"), ("T2M_MIN", "Minimum temperature (T2M_MIN)", "°C"),
                         ("WS2M", "Wind speed at 2 m (WS2M)", "m/s"), ("PS", "Surface pressure (PS)", "kPa")):
    rows.append([label, unit] + [f"{DESC[z][var][0]:.2f} ± {DESC[z][var][1]:.2f}" for z in ZONES])
table(1, "Descriptive statistics of NASA POWER variables, 2015–2025 (mean ± standard deviation; *n* = 4,018 days per point)", rows, [2950, 900, 1550, 1550, 1550])
d = lambda z, v, i=0: DESC[z][v][i]
check(all(d(z, "PRECTOTCORR", 1) > d(z, "PRECTOTCORR") for z in ZONES), "rain SD exceeds mean")
for v in ("GWETTOP", "T2M_MIN", "WS2M", "PS"):
    check(d("hilir", v) == max(d(z, v) for z in ZONES), f"downstream highest {v}")
check(d("hulu", "PS") == min(d(z, "PS") for z in ZONES), "upstream lowest pressure")
P(f"Table 1 shows that the mean daily rainfall is {f2(d('hulu','PRECTOTCORR'))} mm upstream, {f2(d('tengah','PRECTOTCORR'))} mm in the middle zone, and {f2(d('hilir','PRECTOTCORR'))} mm downstream. The standard deviations ({f2(d('hulu','PRECTOTCORR',1))}, {f2(d('tengah','PRECTOTCORR',1))}, and {f2(d('hilir','PRECTOTCORR',1))} mm) exceed the means, which indicates a strongly right-skewed distribution with many days of little rain and few days of very heavy rain (Section 3.1). The downstream zone has the highest soil wetness ({f2(d('hilir','GWETTOP'))}), the warmest nights (minimum temperature {f2(d('hilir','T2M_MIN'))} °C), the strongest wind ({f2(d('hilir','WS2M'))} m/s), and the highest surface pressure ({f2(d('hilir','PS'))} kPa). The upstream zone has the lowest pressure ({f2(d('hulu','PS'))} kPa), in line with the mean cell elevations reported by NASA POWER: 148 m upstream, 118 m in the middle zone, and 33 m downstream.")
H2("2.2", "Data Cleaning")
P(f"The data had no missing values and no duplicated location–date pairs, and each point had all 4,018 days. The physical checks were also satisfied: no soil wetness was outside the 0–1 range, no maximum temperature was below the minimum temperature, and no rainfall was negative. A linear interpolation procedure (gaps of up to three days) was prepared, but there were no missing values to fill. The daily values of the three points were also compared on the same dates. They almost always differ: rainfall values are exactly equal on only {f1(min(rain_ident))}–{f1(max(rain_ident))}% of days, and no variable is identical between two points on more than {f1(max_ident)}% of days (soil wetness, upstream versus middle). This agrees with the points lying in different grid cells, so the rainfall of each zone was retained as a separate feature.")
H2("2.3", "Feature Engineering")
P("All features use only information available on day *t*. The 24 features fall into six groups (Table 2). Among them, the Antecedent Precipitation Index (API) represents antecedent wetness and is computed recursively with a decay coefficient *k* = 0.9, as in (1),")
equation(0, 1)
P("where *R*~{t} is the mean rainfall of the three zones on day *t* (mm).", indent=False)
table(2, "Engineered features", [
    ["Group", "Count", "Features"],
    ["Rainfall", "5", "Rainfall of each zone (rain_upstream, rain_middle, rain_downstream) and the mean and maximum across zones (rain_mean, rain_max)"],
    ["Lags and accumulations", "8", "rain_max at lags of 1–3 days; upstream rainfall at lags of 1 and 2 days; middle rainfall at a lag of 1 day; 3-day and 7-day sums of rain_mean (rain_max_lag1 to rain_max_lag3, rain_upstream_lag1, rain_upstream_lag2, rain_middle_lag1, rain_mean_sum3, rain_mean_sum7)"],
    ["Antecedent precipitation", "1", "API with *k* = 0.9 (api_k09)"],
    ["Soil condition", "4", "Soil wetness upstream and downstream, mean soil wetness, and mean soil wetness at a lag of 1 day (gwet_upstream, gwet_downstream, gwet_mean, gwet_mean_lag1)"],
    ["Atmosphere", "4", "Mean maximum temperature, minimum temperature, wind speed, and pressure (tmax_mean, tmin_mean, ws_mean, ps_mean)"],
    ["Season", "2", "Sine and cosine of the day of year (doy_sin, doy_cos)"]], [2100, 700, 5700], left=(0, 2))
H2("2.4", "Classification Target")
P("The target is the rainfall class of the next day (*t*+1), determined from the largest rainfall among the three zones (rain_max on day *t*+1), so that a class represents the wettest zone. Four classes were used: class 0 (none or very light, <5 mm/day), class 1 (light, 5 to <20 mm/day), class 2 (moderate, 20 to <50 mm/day), and class 3 (heavy, ≥50 mm/day). The heavy-rain limit follows the BMKG definition of heavy rain {bmkg}, whereas the limits of 5 and 20 mm/day were chosen by the authors. Class 3 contains " + str(heavy_all) + " days, two of which (in the training period) exceed 100 mm. A rule to merge the top classes was prepared for the case of fewer than 30 training samples; since the heavy class has " + str(DIST['train'][3]) + f" training samples, all four classes were retained. After removing the first 6 rows (because of lags and rolling windows) and the last row (which has no following day), {n_(R['n'])} samples remain (7 January 2015 to 30 December 2025).")
H2("2.5", "Data Split")
P("The data were split chronologically to prevent leakage of future information into the training data, as also done in {abiola}. The number and percentage of samples in each subset and class are given in Table 3.")
rows = [["Subset", "Period", "Samples", "Class 0", "Class 1", "Class 2", "Class 3"]]
for name, per, sp in (("Training", "2015–2022", "train"), ("Validation", "2023", "val"), ("Test", "2024–2025", "test")):
    rows.append([name, per, f"{n_(N[sp])} ({f1(N[sp]/NTOT*100)}%)"] + [f"{n_(x)} ({f1(x/N[sp]*100)}%)" for x in DIST[sp]])
table(3, "Data split, with the share of each subset in all samples and of each class within a subset", rows, [1100, 1050, 1330, 1330, 1250, 1220, 1220])
check(all(DIST[s][0] > DIST[s][1] > DIST[s][2] > DIST[s][3] for s in DIST), "class counts decrease with intensity")
P(f"Table 3 shows that the training set comprises {n_(N['train'])} days ({f1(N['train']/NTOT*100)}%), the validation set {N['val']} days ({f1(N['val']/NTOT*100)}%), and the test set {N['test']} days ({f1(N['test']/NTOT*100)}%). Class 0 is the majority in all subsets, and the number of samples decreases as rainfall intensity increases. Class 3 is very rare: {DIST['train'][3]} training, {DIST['val'][3]} validation, and only {DIST['test'][3]} test samples. This imbalance motivated the use of macro-F1 and class weighting and calls for caution when interpreting the results of class 3.")
H2("2.6", "Models")
P("Three algorithms were compared. RF combines many decision trees by majority voting {breiman}; the configuration used 300 trees, a maximum depth of 8, a minimum of 3 samples per leaf, and class_weight = balanced_subsample. XGBoost builds a tree ensemble sequentially with gradient optimization and regularization {chen}; the configuration used 300 trees, a depth of 4, a learning rate of 0.05, subsample and column subsample ratios of 0.8, and balanced sample weights. SVM seeks a maximum-margin hyperplane {cortes}; a radial basis function (RBF) kernel was used with feature standardization, class_weight = balanced, and the scikit-learn default values C = 1 and gamma = scale. Class imbalance was handled by weighting, without oversampling, unlike {fiola} and {syaputra}, which used resampling such as the Synthetic Minority Over-sampling Technique (SMOTE) {chawla} or SMOTE with edited nearest neighbors. All models used random_state = 42. The experiments were run with Python " + pyver + " on " + osname + f", scikit-learn {env['sklearn']} {{pedregosa}}, and XGBoost {env['xgboost']}. The hyperparameters were set manually and were not optimized by grid search or cross-validation.")
H2("2.7", "Evaluation")
P("Performance was measured with accuracy, macro-F1, weighted-F1, macro-averaged recall, and per-class precision, recall, and F1-score. Macro-F1, defined in (2), was the primary criterion because it gives the same weight to every class and is therefore not dominated by the majority class {sokolova},")
equation(1, 2)
P("where *K* is the number of classes and *P*~{k} and *R*~{k} are the precision and recall of class *k*.", indent=False)
P("The model was selected by macro-F1 on the validation set (not on the test set) to avoid a selection biased toward the test data. Two baselines were used for comparison: (i) a majority-class baseline that always predicts class 0, computed from the class distribution in Table 3, and (ii) a persistence baseline that uses the class of today’s maximum rainfall as the prediction for the next day. Confusion matrices were computed on the test set for the three models (Section 3.3), with actual classes in rows and predicted classes in columns; detailed per-class metrics are reported for the selected model. Feature importance was analyzed with permutation importance on the test set (20 repeats, macro-F1 score).")
P("Sensitivity to model randomness was examined by retraining RF and XGBoost with the same data and hyperparameters using 30 values of random_state (0 to 29); the validation and test macro-F1 of these runs were summarized by the mean, standard deviation, and range. SVM was excluded because its results do not depend on random_state in this configuration. This check assesses stability only; the final model is still determined from the run with random_state = 42.")

# ============================================================ 3. RESULT AND DISCUSSION
H1("RESULT AND DISCUSSION")
P("This section presents and discusses the results. Section 3.1 describes the data, Section 3.2 compares the three models with the two baselines on the validation and test sets, Section 3.3 examines per-class performance and the confusion matrices, Section 3.4 discusses the effect of distribution differences between periods, Section 3.5 reports feature importance, and Sections 3.6 and 3.7 compare the results with previous studies and describe the limitations.")
H2("3.1", "Data Characteristics")
P("The mean monthly rainfall at the three points is shown in Figure 3, and the distribution of daily rainfall is shown in Figure 4.")
figure("Figure_3_monthly_mean", 4.6, 3, "Mean daily rainfall by month at the three points, 2015–2025")
b = lambda z, mo: f1(BUL[z][mo - 1])
P(f"Figure 3 shows a clear seasonal pattern. Mean daily rainfall peaks in January–February: about {b('hulu',1)} mm/day (January) upstream, {b('tengah',1)} mm/day (January) in the middle zone, and about {b('hilir',2)} mm/day (February) downstream. It then declines to a minimum in August (about {b('hulu',8)}, {b('tengah',8)}, and {b('hilir',8)} mm/day, respectively) and rises again from September to December. The sharpest drop occurs between April and May in the upstream and middle zones (from about {b('hulu',4)} to {b('hulu',5)} mm/day and from {b('tengah',4)} to {b('tengah',5)} mm/day) and between February and March downstream (from about {b('hilir',2)} to {b('hilir',3)} mm/day). Broadly, the wet season spans about November–April and the dry season May–October. The largest difference between points occurs in February, when the downstream zone ({b('hilir',2)} mm/day) is wetter than the upstream ({b('hulu',2)} mm/day) and middle ({b('tengah',2)} mm/day) zones. Except in April, when the two are nearly equal, the monthly mean of the middle point is slightly lower than that of the upstream point. This seasonality motivates the sine and cosine day-of-year features.")
figure("Figure_4_distribution", 4.6, 4, "Distribution of daily rainfall at the three points (logarithmic vertical axis)")
mx = lambda z: f2(DESC[z]["PRECTOTCORR"][2])
P(f"In Figure 4, the highest frequency is in the smallest rainfall bin (about 1,900–2,400 days), and the frequency declines almost continuously with increasing intensity. Rainfall of 50 mm or more occurred on only {ge50['hulu']} days upstream, {ge50['tengah']} days in the middle zone, and {ge50['hilir']} days downstream, and the maximum daily rainfall reached {mx('hulu')}, {mx('tengah')}, and {mx('hilir')} mm, respectively. This strongly right-skewed distribution is consistent with the standard deviations exceeding the means in Table 1 and explains why the heavy-rain class is so small in Table 3. The three histograms have similar shapes; the middle point has the most days in the smallest bin, whereas the downstream point is the most frequent in the range of about 3–21 mm.")
H2("3.2", "Model Performance Comparison")
P("Table 4 summarizes the performance of the three models and of the majority-class and persistence baselines on the validation and test sets.")
rows = [["Model", "Validation accuracy", "Validation macro-F1", "Test accuracy", "Test macro-F1", "Test weighted-F1", "Test macro recall"]]
for k, label in ((RF, "Random Forest"), (XGB, "XGBoost"), (SVM, "SVM (RBF)"), (MAJ, "Majority-class baseline"), (PER, "Persistence baseline")):
    rows.append([label] + [f3(m(k, "val", "acc")), f3(m(k, "val")), f3(m(k, "test", "acc")), f3(m(k, "test")), f3(m(k, "test", "weighted_f1")), f3(m(k, "test", "macro_recall"))])
table(4, "Model performance on the validation set (2023) and the test set (2024–2025)", rows, [1960, 1110, 1110, 980, 980, 1520, 1128])
P(f"According to Table 4, XGBoost has the highest validation macro-F1 ({f3(m(XGB,'val'))}) and was therefore selected as the final model. Its margin over RF ({f3(m(RF,'val'))}) is {f3(margin)}, whereas RF and SVM ({f3(m(SVM,'val'))}) are practically equal. On the test set, RF is higher than XGBoost on all metrics (macro-F1 {f3(m(RF,'test'))} versus {f3(m(XGB,'test'))}). Because only a single data split was evaluated and the validation margin depends on model randomness, as shown below, the order of RF and XGBoost on the validation set cannot be regarded as a meaningful difference. SVM gave the lowest accuracy and macro-F1 on both sets (test accuracy {f3(m(SVM,'test','acc'))}; test macro-F1 {f3(m(SVM,'test'))}), although on the validation set its macro-F1 was nearly the same as that of RF. The cause was not tested specifically; its error pattern is discussed in Section 3.3.")
gap = round((m(XGB, "test", "acc") - m(MAJ, "test", "acc")) * 100)
P(f"Compared with the majority-class baseline, XGBoost is only about {gap} percentage points higher in test accuracy ({f3(m(XGB,'test','acc'))} versus {f3(m(MAJ,'test','acc'))}), but its macro-F1 is about twice as high ({f3(m(XGB,'test'))} versus {f3(m(MAJ,'test'))}). The added value of the model therefore lies mainly in its ability to recognize classes other than the none or very light class rather than in overall accuracy. Compared with the persistence baseline (test accuracy {f3(m(PER,'test','acc'))}; macro-F1 {f3(m(PER,'test'))}), XGBoost is only marginally higher in macro-F1 and is lower in accuracy, SVM is lower on both measures, and RF is higher on both (accuracy {f3(m(RF,'test','acc'))}; macro-F1 {f3(m(RF,'test'))}). In other words, the model selected on the validation data has not been clearly shown to be better than simply repeating today’s rainfall class. The advantage of RF over persistence in macro-F1 is consistent across the 30 values of random_state (Table 5), but it was observed on only one data split and RF was not selected on the validation data, so it needs further testing before it can be claimed. This finding should be kept in mind when interpreting all subsequent results.")
P("Because the model selection rests on a single training run, the sensitivity of the results to model randomness was examined (Table 5).")
rows = [["Model", "Set", "Seed 42", "Mean", "Standard deviation", "Minimum", "Maximum"]]
for mod, ds, label in ((RF, "Validasi", "Validation"), (RF, "Uji", "Test"), (XGB, "Validasi", "Validation"), (XGB, "Uji", "Test")):
    r = SEED[(mod, ds)]
    rows.append([mod, label] + [f3(float(r[c])) for c in ("random_state 42", "Rata-rata", "Simpangan baku", "Min", "Maks")])
table(5, "Macro-F1 of RF and XGBoost over 30 values of random_state (0–29)", rows, [1660, 1150, 1500, 1000, 1250, 970, 970])
sv = lambda mod, c, ds="Validasi": float(SEED[(mod, ds)][c])
dmean = abs(sv(XGB, "Rata-rata") - sv(RF, "Rata-rata"))
check(min(sv(k, "Maks") - sv(k, "Min") for k in (RF, XGB)) > 5 * dmean, "seed ranges much wider than difference of means")
check(sv(RF, "Rata-rata") > sv(XGB, "Rata-rata") and m(XGB, "val") > sv(XGB, "Rata-rata") and seed_x == 15, "RF mean slightly higher; seed 42 above the XGBoost mean; XGBoost ahead in half of the seeds")
P(f"On the validation set, XGBoost exceeds RF for only {seed_x} of the 30 values of random_state, that is, half of them, and the mean validation macro-F1 of RF ({f3(sv(RF,'Rata-rata'))}) is even slightly higher than that of XGBoost ({f3(sv(XGB,'Rata-rata'))}). The ranges of XGBoost ({f3(sv(XGB,'Min'))}–{f3(sv(XGB,'Maks'))}) and RF ({f3(sv(RF,'Min'))}–{f3(sv(RF,'Maks'))}) are much wider than the difference between their means. The selection of XGBoost with random_state = 42, whose value ({f3(m(XGB,'val'))}) lies above the XGBoost mean, therefore cannot be distinguished from chance. On the test set, RF is higher than XGBoost for {of30(seed_rf)} values, and RF is above the persistence baseline (macro-F1 {f3(S['baseline_persistensi_uji'])}) for {of30(seed_rfp)} values, whereas XGBoost is above it for only {seed_xp}. The advantage of RF on the test set is thus consistent with respect to model randomness, but this does not change the fact that RF was not selected on the validation data and that only one data split was examined.")
H2("3.3", "Per-Class Performance and Confusion Matrices")
P(f"Table 6 gives the classification report of the selected model (XGBoost) on the test set, and Figure 5 shows the confusion matrices of the three models. In Figure 5, rows are actual classes, columns are predicted classes, and each cell gives the number of test days; diagonal cells are correct predictions. Each row sums to the number of actual days of the class in Table 3 ({support[0]}, {support[1]}, {support[2]}, and {support[3]}; {nrf} in total), so the three models were tested on the same days.")
rows = [["Class", "Precision", "Recall", "F1-score", "Support"]]
for i, label in enumerate(("0: None or very light (<5 mm)", "1: Light (5 to <20 mm)", "2: Moderate (20 to <50 mm)", "3: Heavy (≥50 mm)")):
    r = REP[XGB][str(i)]
    rows.append([label, f2(r["precision"]), f2(r["recall"]), f2(r["f1-score"]), str(int(r["support"]))])
ma = REP[XGB]["macro avg"]
rows.append(["Macro average", f2(ma["precision"]), f2(ma["recall"]), f2(ma["f1-score"]), str(int(ma["support"]))])
table(6, "Per-class performance of XGBoost on the test set (2024–2025)", rows, [3100, 1100, 1100, 1100, 1100])
check(abs(ma["precision"] - ma["recall"]) < 0.015, "macro precision close to macro recall")
P(f"Table 6 shows that performance decreases as rainfall intensity increases. Class 0 is recognized best (F1 {f2(xrep[0])}), the light class is recognized weakly to moderately ({f2(xrep[1])}), the moderate class poorly ({f2(xrep[2])}), and the heavy class is not detected at all ({f2(xrep[3])}). The macro-averaged precision and recall are {f2(ma['precision'])} and {f2(ma['recall'])}, respectively, consistent with the XGBoost test macro-F1 in Table 4 ({f3(m(XGB,'test'))}).")
figure("Figure_5_confusion_matrices", 5.8, 5, "Confusion matrices on the test set (2024–2025): (a) Random Forest, (b) XGBoost (selected model), and (c) SVM with an RBF kernel")
low_rf = int(arf[2, :2].sum())
P(f"For RF (Figure 5(a)), the diagonal sums to {diag_sum(arf)} = {drf} days, giving an accuracy of {drf}/{nrf} = {f3(drf/nrf)}, as in Table 4. Of the {wrf} wrong predictions, {jrf} ({f1(jrf/wrf*100)}%) fall in an adjacent class; the largest errors are {arf[0,1]} none or very light days predicted as light and {arf[1,0]} light days predicted as none or very light. Of the {support[2]} moderate days, {low_rf} ({f1(low_rf/support[2]*100)}%) were predicted as a lower class and only {arf[2,2]} ({f1(arf[2,2]/support[2]*100)}%) were correct. All {w(heavy_test)} heavy-rain days were misclassified ({w(int(arf[3,1]))} as light and {w(int(arf[3,2]))} as moderate), and both class-3 predictions made by RF were wrong (both were light days).")
low_x = int(ax_[2, :2].sum())
P(f"For XGBoost (Figure 5(b)), the diagonal sums to {diag_sum(ax_)} = {dx} days, giving an accuracy of {dx}/{nx} = {f3(dx/nx)}. Of the {wx} wrong predictions, {jx} ({f1(jx/wx*100)}%) fall in an adjacent class, for example {ax_[0,1]} none or very light days predicted as light and {ax_[2,1]} moderate days predicted as light. Of the {support[2]} moderate days, {low_x} ({f1(low_x/support[2]*100)}%) were predicted as a lower class. All {w(heavy_test)} heavy-rain days were misclassified ({w(int(ax_[3,1]))} as light and {w(int(ax_[3,2]))} as moderate), and all {w(n3x)} class-3 predictions were wrong ({w(int(ax_[0,3]))} none or very light day, {w(int(ax_[1,3]))} light days, and {w(int(ax_[2,3]))} moderate day). This explains the zero precision and recall of class 3 in Table 6.")
up0 = int(asv[0, 1:].sum())
P(f"For SVM (Figure 5(c)), the diagonal sums to {diag_sum(asv)} = {dsv} days, giving an accuracy of {dsv}/{nsv} = {f3(dsv/nsv)}, the lowest of the three models. Unlike RF and XGBoost, SVM spreads its predictions toward higher classes: class 2 receives {asv[:,2].sum()} predictions (against {support[2]} actual days) and class 3 receives {asv[:,3].sum()} predictions (against {support[3]} actual days). This pattern is probably related to class_weight = balanced, which gives a large weight to rare classes. As a result, the moderate-class recall of SVM ({asv[2,2]}/{support[2]} = {f1(asv[2,2]/support[2]*100)}%) is higher than that of RF ({f1(arf[2,2]/support[2]*100)}%) and XGBoost ({f1(ax_[2,2]/support[2]*100)}%), but at the cost of {up0} of the {support[0]} none or very light days being predicted as a higher class, with only {asv[0,0]} ({f1(asv[0,0]/support[0]*100)}%) correct. Of the {wsv} wrong predictions, {jsv} ({f1(jsv/wsv*100)}%) fall in an adjacent class, a lower share than for RF and XGBoost. All {asv[:,3].sum()} class-3 predictions were wrong, and of the {w(heavy_test)} actual heavy-rain days, {w(int(asv[3,1]))} were predicted as light and {w(int(asv[3,2]))} as moderate.")
P(f"Overall, the three matrices in Figure 5 share the same pattern: the largest cell is class 0 predicted as class 0, followed by class 1 predicted as class 1, and none of the {w(heavy_test)} heavy-rain days is predicted correctly by any model. This is expected because the extreme class is rare ({DIST['train'][3]} training and only {heavy_test} test samples) and is physically difficult to predict one day ahead from today’s features. With only {w(heavy_test)} test samples, the F1-score of the heavy class is also statistically very unstable. This finding matters for early warning: the current models are not adequate for detecting heavy rain and must not be presented as an early warning system.")
H2("3.4", "Effect of Distribution Differences between Periods")
sh = lambda sp, i: f1(DIST[sp][i] / N[sp] * 100)
check(DIST["val"][0] / N["val"] > DIST["train"][0] / N["train"] > DIST["test"][0] / N["test"], "2023 drier, test period wetter")
va = [m(k, "val", "acc") for k in (RF, XGB, SVM)]; ta = [m(k, "test", "acc") for k in (RF, XGB, SVM)]
check(min(va) > max(ta), "validation accuracies all above test accuracies")
P(f"Table 3 also shows that the class distribution differs between periods. Class 0 accounts for {sh('train',0)}% of the training data, {sh('val',0)}% of the validation data (2023), and {sh('test',0)}% of the test data. In other words, 2023 was relatively dry and 2024–2025 relatively wet (the light and moderate classes account for {sh('test',1)}% and {sh('test',2)}% of the test data). This difference may explain why validation accuracy ({f3(min(va))}–{f3(max(va))}) is higher than test accuracy ({f3(min(ta))}–{f3(max(ta))}) in Table 4. Validation accuracy is even around the share of the majority class in the validation data ({f3(m(MAJ,'val','acc'))}), so accuracy is not an informative measure here. Macro-F1, which is relatively stable between periods (for example, {f3(m(XGB,'val'))} on validation and {f3(m(XGB,'test'))} on test for XGBoost, and {f3(m(RF,'val'))} and {f3(m(RF,'test'))} for RF), is more informative than accuracy.")
H2("3.5", "Feature Importance")
lst = ", ".join(f"{en(r.fitur)} ({f4(r.mean)})" for r in positive[:-1]) + f", and {en(positive[-1].fitur)} ({f4(positive[-1].mean)})"
P(f"Figure 6 shows the permutation importance of XGBoost (the selected model) on the test set. Only {w(len(positive))} of the 24 features have a positive mean decrease in macro-F1: {lst}.")
figure("Figure_6_permutation_importance", 4.4, 6, "Permutation importance (decrease in macro-F1) of the 24 features, XGBoost, test set. Error bars show the standard deviation over 20 repeats.")
r0, r1 = positive[0], positive[1]
P(f"Figure 6 shows that no feature clearly stands out as helpful: even the largest mean decrease is only about {f3(IMP['mean'].max())}, and many error bars overlap and include zero. Only {en(r0.fitur)} ({f4(r0.mean)} ± {f4(r0.std)}) and {en(r1.fitur)} ({f4(r1.mean)} ± {f4(r1.std)}) have a mean larger than their standard deviation. They represent the season and the largest rainfall among the zones two days earlier, so it is plausible that such information helps prediction, but this cannot yet be confirmed.")
P(f"Two points should be noted. First, because the standard deviation of most features is as large as or larger than the mean, the feature ranking cannot be considered certain. Second, {n_neg} features have negative mean values, which means that permuting them did not reduce performance. The most negative is {en(worst[0])} ({f4(IMP['mean'].min())}), followed by {en(worst[1])}, {en(worst[2])}, and {en(worst[3])}. For {en(worst[0])}, the gain in macro-F1 after permutation is several times its standard deviation, which suggests that what the model learned from this feature in the training period did not carry over to the test period, although this explanation was not tested. The importance measured on this test set therefore cannot be used to identify reliable predictors. Because many features are correlated, the importance of each may also be divided among them and appear smaller than its true contribution. Abiola *et al.* {{abiola}} reported humidity, cloud cover, dew point, and visibility as the dominant predictors; a direct comparison is limited because this study did not include air humidity or cloud variables.")
H2("3.6", "Comparison with Previous Studies")
P("The results cannot be compared directly with the accuracies in {abiola} (76.28%) and {hidayat} (85%) because the designs differ: both model rainfall as a binary variable, the study in {abiola} uses same-day variables, and the study in {hidayat} uses BMKG station data, whereas this study models four intensity classes one day ahead from gridded reanalysis data. Four-class classification at the *t*+1 horizon is inherently harder, so lower accuracy and macro-F1 do not by themselves mean that the models are worse. On the test data, both tree ensembles (RF and XGBoost) are above SVM, in line with {abiola}, which reported RF to be better than SVM, and qualitatively with {fiola}, which reported RF to be better than decision tree and SVM in product quality classification from sensor data. The study in {hidayat}, which did not test SVM, also reported RF as the best model. However, the differences among the three models on the validation data are small, and on the test data only RF is clearly separated from the other two (Table 4).")
P("The closest study in terms of data and classes is {ramadani}, which used NASA POWER and multiclass classification. It reported an accuracy of 0.82 and a macro-F1 of about 0.40, with F1-scores of 0.22 for the moderate class and 0.07 for the heavy class. The same pattern appears here: accuracy is driven by the majority class, and the moderate and heavy classes are difficult to recognize (Table 6) even though class weighting (or SMOTE in {ramadani}) was applied. This similarity suggests that the limitation for extreme classes is related to the number of samples and the nature of reanalysis data, not merely to the choice of algorithm.")
H2("3.7", "Limitations")
P("This study has several limitations. First, the data come from reanalysis (NASA POWER) rather than from rain gauges in the watershed. An evaluation in Bali showed that NASA POWER rainfall tends to be lower than observations {dharmayasa}; validation against station data of the Mesuji Sekampung River Basin Organization or BMKG has not been carried out. Second, each zone is represented by only one 0.5° × 0.625° grid cell, and the upstream point (Batutegi Dam) lies only about 0.6 km south of a cell boundary, so the value of that cell does not necessarily represent the catchment upstream of the dam. Soil wetness of the middle point enters the models only through the average across zones. The locations of the middle and downstream points are approximate; since the data are cell averages, the results would change only if a point moved to another cell.")
P(f"Third, the heavy-rain class is very small ({heavy_test} test samples; Table 3), so its evaluation is not reliable. The class limits of 5 and 20 mm/day were chosen by the authors, and the sensitivity of the results to these limits was not tested. Fourth, the evaluation used a single chronological split without walk-forward validation, and the hyperparameters were set manually without systematic optimization. Model selection is very sensitive to data splitting and model randomness: XGBoost exceeded RF on the validation data for only {seed_x} of 30 values of random_state (Table 5). Fifth, the selected model (XGBoost) exceeded the persistence baseline on the test set only marginally in macro-F1 and not in accuracy, and in only {seed_xp} of 30 values of random_state, while the advantage of RF over that baseline has been observed on only one data split (Table 4), so the added value of the features and algorithms has not been firmly demonstrated. Finally, neither flood event records from disaster management agencies nor river discharge data were used, so the results are predictions of rainfall classes rather than flood predictions.")

# ============================================================ 4. CONCLUSION
H1("CONCLUSION")
P(f"This study compared RF, XGBoost, and SVM for classifying next-day rainfall intensity in the Way Sekampung Watershed using 2015–2025 NASA POWER data and chronological validation. XGBoost was selected by validation macro-F1 ({f3(m(XGB,'val'))}), above RF ({f3(m(RF,'val'))}), but this order is unstable with respect to model randomness (Table 5). On the test set, RF obtained an accuracy of {f3(m(RF,'test','acc'))} and a macro-F1 of {f3(m(RF,'test'))}, XGBoost {f3(m(XGB,'test','acc'))} and {f3(m(XGB,'test'))}, and SVM {f3(m(SVM,'test','acc'))} and {f3(m(SVM,'test'))}. The macro-F1 of XGBoost is about twice that of the majority-class baseline ({f3(m(MAJ,'test'))}) but only marginally above that of the persistence baseline ({f3(m(PER,'test'))}), whose accuracy it did not reach. Only RF exceeded persistence on both measures, and although its higher macro-F1 was consistent across the 30 values of random_state, it needs further testing because RF was not selected on the validation data and only one data split was used. The selected model recognizes the none or very light class reasonably well (F1 {f2(xrep[0])}), is weak for the light and moderate classes, and does not detect the heavy class. These results can therefore serve only as a preliminary basis for developing early warning and cannot yet be used operationally.")
P("Future work should (i) validate and bias-correct NASA POWER data against station data and select grid points based on the watershed boundary; (ii) add flood event and river discharge data so that predictions can be linked directly to floods; (iii) address the extreme classes with dedicated techniques, such as threshold adjustment, class merging, or SMOTE-based resampling of the training data {chawla}, which was reported to improve minority-class detection in RF-based churn prediction {syaputra}, and extend the data period; (iv) use walk-forward validation, hyperparameter optimization, and averaging over several values of random_state, and add features that can consistently outperform persistence; and (v) explore time series models such as long short-term memory networks.")

# ============================================================ statements
body_pp = lambda: pPr_of(46)
def HL(r_list):
    for r in r_list:
        rp = r.find(qn("w:rPr"))
        if rp is None:
            rp = el("w:rPr"); r.insert(0, rp)
        rp.append(el("w:highlight", val="yellow"))

def S_par(text, highlight=False):
    p = para(body_pp(), text)
    if highlight:
        HL(p.findall(qn("w:r")))
    new.append(p)

H1u("ACKNOWLEDGEMENTS")
S_par("The data were obtained from the National Aeronautics and Space Administration (NASA) Langley Research Center’s Prediction Of Worldwide Energy Resources (POWER) project, funded through the NASA Earth Science Division.")
H1u("FUNDING INFORMATION")
S_par("Authors state no funding involved.")
H1u("AUTHOR CONTRIBUTIONS STATEMENT")
S_par("This journal uses the Contributor Roles Taxonomy (CRediT) to recognize individual author contributions.")
credit = copy.deepcopy(K[57])
crow = credit.findall(qn("w:tr"))
assert len(crow) == 4
protos = [copy.deepcopy(crow[1]), copy.deepcopy(crow[2]), copy.deepcopy(crow[2]), copy.deepcopy(crow[3])]
for r in crow[1:]:
    credit.remove(r)
NAMES = ["Afifah Fauziah", "Nadia Faraj Alyafaatin Simbolon", "M. Syamsuddin Wisnubroto", "Indah Suciati"]
ROLE_COLS = "C M So Va Fo I R D O E Vi Su P Fu".split()
STUDENT, LECTURER = "C So Fo I D O Vi".split(), "M Va E Su".split()
ROLES = [STUDENT, STUDENT, LECTURER, LECTURER]
for r_ in ROLES:   # JAIC: at least one of C/M/Fo/I and one of O/E for every author
    assert set(r_) & {"C", "M", "Fo", "I"} and set(r_) & {"O", "E"}
if ANON:
    NAMES = [f"Author {i}" for i in range(1, 5)]
header = [("".join(t.text or "" for t in tc.iter(qn("w:t")))).strip() for tc in crow[0].findall(qn("w:tc"))]
assert header[1:] == ROLE_COLS, header
for tr, name, roles in zip(protos, NAMES, ROLES):
    cells = tr.findall(qn("w:tc"))
    for j, tc in enumerate(cells):
        ps = tc.findall(qn("w:p"))
        rp = next((r.find(qn("w:rPr")) for r in ps[0].findall(qn("w:r")) if r.find(qn("w:rPr")) is not None), None)
        for extra in ps[1:]:
            tc.remove(extra)
        for c in list(ps[0]):
            if c.tag != qn("w:pPr"):
                ps[0].remove(c)
        if j == 0:
            ps[0].append(run(name, rp))
        else:
            shd = tc.find(qn("w:tcPr") + "/" + qn("w:shd"))
            if shd is not None:
                shd.getparent().remove(shd)
            pp_ = ps[0].find(qn("w:pPr"))
            if pp_ is None:
                pp_ = el("w:pPr"); ps[0].insert(0, pp_)
            if pp_.find(qn("w:jc")) is None:
                pp_.insert(0, el("w:jc", val="center"))
            if ROLE_COLS[j - 1] in roles:
                ps[0].append(run("\u2713", rp))
    credit.append(tr)
NAME_W = 3150
cols = credit.find(qn("w:tblGrid")).findall(qn("w:gridCol"))
rest_w = (8788 - NAME_W) // (len(cols) - 1)
for j, g in enumerate(cols):
    g.set(qn("w:w"), str(NAME_W if j == 0 else rest_w))
for tr in credit.findall(qn("w:tr")):
    for j, tc in enumerate(tr.findall(qn("w:tc"))):
        cw = tc.find(qn("w:tcPr") + "/" + qn("w:tcW"))
        cw.set(qn("w:w"), str(NAME_W if j == 0 else rest_w)); cw.set(qn("w:type"), "dxa")
tw = credit.find(qn("w:tblPr") + "/" + qn("w:tblW"))
tw.set(qn("w:w"), str(NAME_W + rest_w * (len(cols) - 1))); tw.set(qn("w:type"), "dxa")
new.append(credit)
blank()
new.append(copy.deepcopy(K[59]))
H1u("CONFLICT OF INTEREST STATEMENT")
S_par("Authors state no conflict of interest.")
H1u("DATA & CODE AVAILABILITY")
S_par("The data that support the findings of this study are openly available from the NASA POWER Project at https://power.larc.nasa.gov/ (POWER daily data service, version 2.10.5, agroclimatology community; accessed 3 December 2026).")
S_par("The analysis code and processed results are available from the corresponding author" + ("" if ANON else ", MSW,") + " upon reasonable request.")
H1u("DECLARATION OF GENERATIVE AI AND AI-ASSISTED TECHNOLOGIES")
S_par("During the preparation of this manuscript, the authors used Claude (Claude Opus 5.5, Anthropic) to translate, restructure, and rewrite the manuscript for the journal template; to edit the language; and to check the references and the consistency of reported values against the analysis outputs. The authors reviewed and edited the output and take full responsibility for the accuracy, originality, integrity, and final content of the published work.")

H1u("REFERENCES")
REF_PP = pPr_of(87)
REF_R = K[87].findall(qn("w:r"))
REF_R = next(r for r in REF_R if r.find(qn("w:t")) is not None and "Nguyen" in (r.find(qn("w:t")).text or "")).find(qn("w:rPr"))
for i, key in enumerate(order, 1):
    p = el("w:p"); p.append(copy.deepcopy(REF_PP))
    p.append(run(f"[{i}]\t", REF_R))
    for r in rich(REFS[key], REF_R):
        p.append(r)
    new.append(p)
assert set(order) == set(REFS), f"uncited: {set(REFS) - set(order)}"

if failed:
    print("BUILD STOPPED - these claims no longer match the results; revise the wording:")
    for x in failed:
        print("  -", x)
    sys.exit(1)

# ============================================================ assemble
for c in K[9:-1]:
    body.remove(c)
for blk in new:
    sectPr.addprevious(blk)

# keep run and paragraph properties in the order required by the OOXML schema
RPR = ("rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid vanish "
       "webHidden color spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath").split()
PPR = ("pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs suppressAutoHyphens kinsoku "
       "wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents "
       "suppressOverlap jc textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange").split()
for tag, names in (("w:rPr", RPR), ("w:pPr", PPR)):
    rank = {qn("w:" + n): i for i, n in enumerate(names)}
    for node in body.iter(qn(tag)):
        kids = list(node)
        ordered = sorted(kids, key=lambda c: rank.get(c.tag, len(rank)))
        seen, final = set(), []
        for c in ordered:
            if c.tag in rank and c.tag in seen:
                continue
            seen.add(c.tag); final.append(c)
        if final != kids:
            for c in kids:
                node.remove(c)
            for c in final:
                node.append(c)

# unique drawing ids
for i, d_ in enumerate(body.iter(qn("wp:docPr")), 1):
    d_.set("id", str(100 + i))

# running title in the default footer
ft = tpl.sections[0].footer._element
ts = [t for t in ft.iter(qn("w:t"))]
joined = "".join(t.text or "" for t in ts)
assert "(First Author)" in joined, joined
start = next(i for i, t in enumerate(ts) if (t.text or "").startswith("Paper"))
end = next(i for i, t in enumerate(ts) if "First Author" in (t.text or ""))
ts[start].text = "Next-Day Rainfall Intensity Classification in the Way Sekampung …" + ("" if ANON else " (Afifah Fauziah)")
for t in ts[start + 1:end + 1]:
    t.text = ""

# drop relationships to template sample pictures that are no longer referenced
used = set()
for e in tpl.element.iter():
    for k_, v in e.attrib.items():
        if k_.startswith("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"):
            used.add(v)
for rid, rel in list(tpl.part.rels.items()):
    if rid not in used and rel.reltype.rsplit("/", 1)[-1] in ("image", "oleObject", "package", "hdphoto", "hyperlink"):
        del tpl.part.rels[rid]

cp = tpl.core_properties
cp.title = TITLE
cp.author = "" if ANON else "Afifah Fauziah, Nadia Faraj Alyafaatin Simbolon, M. Syamsuddin Wisnubroto, Indah Suciati"
cp.last_modified_by = "" if ANON else "M. Syamsuddin Wisnubroto"
cp.subject = ""; cp.keywords = "; ".join(KEYWORDS); cp.comments = ""; cp.category = ""
tpl.save(OUT)
print("saved:", OUT)
print("title words:", len(TITLE.split()), "| abstract words:", len(ABSTRACT.split()), "| references:", len(order))
print("reference order:", order)
