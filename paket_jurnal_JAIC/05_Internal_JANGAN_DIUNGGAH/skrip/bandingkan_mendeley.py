"""Compare a manuscript copy that has been through Mendeley (Cite or Desktop plugin) with the original.

Usage: python bandingkan_mendeley.py <original.docx> <tested_copy.docx>

Reports, for each file: how citations are stored (Word fields made for the Mendeley Desktop plugin,
or the content controls Mendeley Cite writes after conversion), the in-text citations in reading order,
the reference list, and every paragraph of the body whose text changed."""
import sys, re, zipfile, difflib
from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
q = lambda t: f"{{{W}}}{t}"


def load(path):
    z = zipfile.ZipFile(path)
    xml = z.read("word/document.xml").decode("utf-8")
    root = etree.fromstring(xml.encode("utf-8"))
    paras = []
    for p in root.find(q("body")).iter(q("p")):
        t = "".join(x.text or "" for x in p.iter(q("t")))
        if t.strip():
            paras.append(t.strip())
    tags = [e.get(q("val")) or "" for e in root.iter(q("tag"))]
    store = {
        "field CSL_CITATION (Mendeley Desktop)": xml.count("ADDIN CSL_CITATION"),
        "field Mendeley Bibliography": xml.count("ADDIN Mendeley Bibliography"),
        "content control MENDELEY_CITATION (Mendeley Cite)": sum("MENDELEY_CITATION" in t for t in tags),
        "content control MENDELEY_BIBLIOGRAPHY": sum("MENDELEY_BIBLIOGRAPHY" in t for t in tags),
    }
    i = next(k for k, x in enumerate(paras) if x.upper().startswith("REFERENCES"))
    body, refs = paras[:i], paras[i + 1:]
    cites = re.findall(r"\[\d+\](?:\s*[–-]\s*\[\d+\])?", "\n".join(body))
    refs = [x for x in refs if re.match(r"^\[\d+\]", x)]
    return store, body, cites, refs


a, b = (load(p) for p in sys.argv[1:3])
for name, (store, body, cites, refs) in (("ASLI", a), ("UJI", b)):
    print(f"== {name}: {sys.argv[1 if name == 'ASLI' else 2].split('/')[-1]}")
    for k, v in store.items():
        print(f"   {k}: {v}")
    print(f"   sitasi di teks: {len(cites)} | entri pustaka: {len(refs)}")

print("\n== Sitasi di teks (urutan baca)")
print("   sama persis" if a[2] == b[2] else "\n".join("   " + l for l in difflib.unified_diff(a[2], b[2], "asli", "uji", lineterm="", n=0)))

print("\n== Daftar pustaka")
if a[3] == b[3]:
    print("   sama persis")
else:
    for x, y in zip(a[3], b[3]):
        if x != y:
            print("   ASLI:", x)
            print("   UJI :", y)
            sm = difflib.SequenceMatcher(None, x, y)
            print("   beda:", [(x[i1:i2], y[j1:j2]) for t, i1, i2, j1, j2 in sm.get_opcodes() if t != "equal"])
    if len(a[3]) != len(b[3]):
        print(f"   jumlah entri berbeda: {len(a[3])} vs {len(b[3])}")

print("\n== Paragraf badan naskah yang berubah")
changed = [(x, y) for x, y in zip(a[1], b[1]) if x != y]
for x, y in changed:
    sm = difflib.SequenceMatcher(None, x, y)
    print("   -", [(x[i1:i2], y[j1:j2]) for t, i1, i2, j1, j2 in sm.get_opcodes() if t != "equal"][:6], "|", x[:60])
if len(a[1]) != len(b[1]):
    print(f"   jumlah paragraf berbeda: {len(a[1])} vs {len(b[1])}")
if not changed and len(a[1]) == len(b[1]):
    print("   tidak ada")
