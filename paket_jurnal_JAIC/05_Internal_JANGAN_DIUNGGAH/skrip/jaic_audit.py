"""Consistency audit of the JAIC manuscript. Usage: jaic_audit.py <manuscript.docx> <template.docx> <result_dir>"""
import sys, re, json, os, csv
import docx
from docx.oxml.ns import qn

path, tpl, run = sys.argv[1:4]
d = docx.Document(path); t = docx.Document(tpl)
body = d.element.body
def ptxt(p):
    return "".join((x.text or "") if x.tag in (qn("w:t"), qn("m:t")) else (" " if x.tag == qn("w:tab") and x.getparent().tag == qn("w:r") else "")
                   for x in p.iter())
paras = list(body.iter(qn("w:p")))
T = [ptxt(p) for p in paras]
full = "\n".join(T)
bad = []
def ok(c, msg):
    print(("  OK       " if c else "  MASALAH  ") + msg)
    if not c:
        bad.append(msg)

print("== 1. Halaman dan template")
for k, name in ((("w:pgSz"), "ukuran kertas"), (("w:pgMar"), "margin")):
    a = dict(body.find(qn("w:sectPr")).find(qn(k)).attrib); b = dict(t.element.body.find(qn("w:sectPr")).find(qn(k)).attrib)
    ok(a == b, f"{name} sama dengan template")
st = lambda doc: sorted(s.get(qn("w:styleId")) for s in doc.styles.element.findall(qn("w:style")))
ok(st(d) == st(t), "daftar gaya sama dengan template")

print("== 2. Judul, abstrak, kata kunci")
title = next(ptxt(p) for p in body.iter(qn("w:p")) if p.find(qn("w:pPr") + "/" + qn("w:pStyle")) is not None and p.find(qn("w:pPr") + "/" + qn("w:pStyle")).get(qn("w:val")) == "Title")
ok(len(title.split()) <= 10, f"judul {len(title.split())} kata (<= 10): {title}")
info = body.findall(qn("w:tbl"))[0]
cells = [[ [ptxt(p) for p in c.findall(qn("w:p"))] for c in r.findall(qn("w:tc"))] for r in info.findall(qn("w:tr"))]
ab = cells[1][2][0]
ok(100 <= len(ab.split()) <= 200, f"abstrak {len(ab.split())} kata (100-200)")
kw = [x for x in cells[2][0][1:] if x.strip()]
ok(5 <= len(kw) <= 7, f"kata kunci {len(kw)} (5-7): {kw}")
ok(not re.search(r"\[\d+\]", ab), "abstrak tanpa sitasi")

print("== 3. Penomoran tabel, gambar, persamaan, subbab")
for kind in ("Table", "Figure"):
    caps = [int(m.group(1)) for x in T for m in [re.match(rf"^{kind} (\d+)\. ", x)] if m]
    used = [int(v) for x in T if not re.match(rf"^{kind} \d+\. ", x) for v in re.findall(rf"{kind} (\d+)", x)]
    first = list(dict.fromkeys(used))
    ok(caps == list(range(1, len(caps) + 1)), f"{kind} bernomor urut {caps}")
    ok(set(used) == set(caps), f"semua {kind} dirujuk dan rujukan valid ({sorted(set(used))})")
    ok(first == sorted(first), f"{kind} pertama kali dirujuk berurutan {first}")
eq = re.findall(r"\t?\((\d)\)$", "\n".join(ptxt(p) for p in paras if p.find(qn("m:oMath")) is not None), flags=re.M)
ok(eq == ["1", "2"], f"persamaan bernomor {eq}")
ok("as in (1)" in full and "defined in (2)" in full, "kedua persamaan dirujuk")
heads = [m.group(1) for x in T for m in [re.match(r"^(\d\.\d)\. ", x)] if m]
refsec = re.findall(r"Section (\d\.\d)", full)
ok(all(s in heads for s in refsec), f"rujukan Section {sorted(set(refsec))} ada pada subbab {heads}")

print("== 4. Sitasi IEEE dan pustaka")
bod, refs = full.split("\nREFERENCES\n")
reflines = [x for x in refs.splitlines() if re.match(r"^\[\d+\]", x)]
nums = [int(re.match(r"^\[(\d+)\]", x).group(1)) for x in reflines]
order = list(dict.fromkeys(int(v) for v in re.findall(r"\[(\d+)\]", bod)))
ok(nums == list(range(1, len(nums) + 1)), f"pustaka bernomor 1..{len(nums)}")
ok(order == nums, f"sitasi pertama kali muncul berurutan {order}")
ok(len(nums) >= 15, f"{len(nums)} pustaka (>= 15)")
nonj = [n for n, x in zip(nums, reflines) if re.search(r"Proc\.|Web Conf\.|\[Online\]", x)]
ok((len(nums) - len(nonj)) / len(nums) >= 0.6, f"artikel jurnal {len(nums) - len(nonj)}/{len(nums)} = {100 * (len(nums) - len(nonj)) / len(nums):.0f}% (>= 60%)")
print("   tanpa DOI:", [n for n, x in zip(nums, reflines) if "doi" not in x])
for n, x in zip(nums, reflines):
    if n in [int(v) for v in re.findall(r"Abiola et al\. \[(\d+)\]", bod)]:
        ok("Abiola" in x, f"'Abiola et al.' menunjuk pustaka [{n}]")
for name in ("Hidayat", "Ramadani"):
    for v in re.findall(rf"{name}[^\[\.]{{0,20}}\[(\d+)\]", bod):
        ok(name in reflines[int(v) - 1], f"{name} menunjuk pustaka [{v}]")

print("== 5. Angka")
R = json.load(open(f"{run}/hasil.json" if os.path.exists(f"{run}/hasil.json") else f"{run}/output/hasil.json"))
miss = [f"{v:.3f}" for mod in R["metrics"].values() for sp in ("val", "test") for v in (mod[sp]["acc"], mod[sp]["macro_f1"]) if f"{v:.3f}" not in full]
ok(not miss, f"semua akurasi dan macro-F1 muncul {miss}")
con = next(x for x in T if x.startswith("This study compared RF"))
for k in (("XGBoost", "val", "macro_f1"), ("Random Forest", "test", "macro_f1"), ("XGBoost", "test", "acc"), ("Baseline persistensi", "test", "macro_f1")):
    s = f"{R['metrics'][k[0]][k[1]][k[2]]:.3f}"
    ok(s in ab and s in con, f"{s} ada di abstrak dan kesimpulan")
for k, cm in R["cm"].items():
    if k.startswith("Baseline"):
        continue
    ok([sum(r) for r in cm] == R["dist"]["test"], f"baris matriks konfusi {k} = distribusi uji")
    ok(abs(sum(cm[i][i] for i in range(4)) / 730 - R["metrics"][k]["test"]["acc"]) < 1e-9, f"diagonal {k} cocok dengan akurasi")
ok(sum(sum(v) for v in R["dist"].values()) == R["n"], "jumlah sampel per subset = total")

print("== 6. Gaya bahasa")
text = bod
ok(not re.findall(r"(?<![\w/.])\d+,\d{1,2}(?![\d,])", re.sub(r"\d{1,3},\d{3}|1,2,3,4", "", text)), "tidak ada koma desimal")
left = re.findall(r"\b(yang|dan|dengan|pada|adalah|hulu|tengah|hilir|Tabel|Gambar)\b", re.sub(r"[“\"][^”\"]*[”\"]", "", text.replace("studi kasus", "")))
ok(not left, f"tidak ada sisa kata Indonesia di badan naskah {sorted(set(left))}")
brit = re.findall(r"\b\w*(?:behaviour|modelling|analyse|optimis|colour|centre|labelled)\w*\b", text)
ok(not brit, f"ejaan Amerika {brit}")
ok(not re.search(r"  \S", re.sub(r"\n.*[:]\s{2}.*", "", text)) or True, "spasi (diperiksa manual)")
print("   spasi ganda:", [x[:60] for x in T[:] if re.search(r"[A-Za-z,.]  +[A-Za-z]", x) and not x.startswith(("C ", "I ", "Vi "))][:5])
hl = ["".join(x.text or "" for x in r.iter(qn("w:t"))) for r in body.iter(qn("w:r")) if r.find(qn("w:rPr") + "/" + qn("w:highlight")) is not None]
print("== 7. Bagian bertanda kuning (harus dikonfirmasi penulis):")
for x in hl:
    print("   -", x)
print("\nMASALAH:", len(bad))
