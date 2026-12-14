"""Match three formatting details to the examples in the JAIC template.

Usage: python samakan_template.py <in.docx> <out.docx>

1. Data tables (those whose preceding paragraph is a "Table N." caption): header row not bold and every cell
   centered, as in the template's Table 1 (the multi-line "Features" column of Table 2 included, as the user asked).
2. Captions: table captions without extra spacing (as the template's "Table 1."); figure captions with 3 pt before
   and after (as the template's "Figure 1.").
3. The corresponding author's email becomes a mailto hyperlink in the Hyperlink style, as in the template.

Only word/document.xml and word/_rels/document.xml.rels change; every other part, including the Mendeley fields,
is copied byte for byte. Run it after sisip_mendeley.py when the manuscript is rebuilt."""
import sys, re, zipfile
from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PR = "http://schemas.openxmlformats.org/package/2006/relationships"
q = lambda t: f"{{{W}}}{t}"
src, dst = sys.argv[1:3]

zin = zipfile.ZipFile(src)
doc = etree.fromstring(zin.read("word/document.xml"))
rels = etree.fromstring(zin.read("word/_rels/document.xml.rels"))
body = doc.find(q("body"))
text = lambda e: "".join(t.text or "" for t in e.iter(q("t")))
log = []

def ppr(p):
    x = p.find(q("pPr"))
    if x is None:
        x = etree.SubElement(p, q("pPr")); p.remove(x); p.insert(0, x)
    return x

def set_jc(p, val):
    pp = ppr(p); jc = pp.find(q("jc"))
    if jc is None:
        jc = etree.Element(q("jc"))
        # keep schema order: jc comes after spacing/ind and before rPr
        after = [c for c in pp if etree.QName(c).localname in ("pStyle", "keepNext", "keepLines", "pageBreakBefore", "widowControl", "numPr", "tabs", "spacing", "ind")]
        (after[-1].addnext(jc) if after else pp.insert(0, jc))
    jc.set(q("val"), val)

# ---- 1 and 2: captions and data tables
for el in list(body):
    if el.tag != q("p"):
        continue
    t = text(el).strip()
    m = re.match(r"^(Table|Figure) (\d+)\. ", t)
    if not m:
        continue
    pp = ppr(el); sp = pp.find(q("spacing"))
    if m.group(1) == "Table":
        if sp is not None:
            pp.remove(sp)
        log.append(f"keterangan Table {m.group(2)}: spasi dihapus")
        tbl = el.getnext()
        assert tbl is not None and tbl.tag == q("tbl"), f"Table {m.group(2)} tidak langsung diikuti tabel"
        rows = tbl.findall(q("tr"))
        nb = nc = 0
        for i, tr in enumerate(rows):
            for tc in tr.findall(q("tc")):
                for p in tc.iter(q("p")):
                    set_jc(p, "center"); nc += 1
                    if i == 0:
                        for b in p.iter(q("b"), q("bCs")):
                            b.getparent().remove(b); nb += 1
        log.append(f"  Table {m.group(2)}: {nc} paragraf sel rata tengah, {nb} tanda tebal dihapus di baris judul")
    else:
        assert sp is not None, f"Figure {m.group(2)} tanpa spacing"
        sp.set(q("before"), "60"); sp.set(q("after"), "60")
        log.append(f"keterangan Figure {m.group(2)}: spasi 3 pt sebelum dan sesudah")

# ---- 3: email hyperlink
paras = [p for p in body.iter(q("p")) if text(p).startswith("Email: ")]
assert len(paras) <= 1
if paras:
    p = paras[0]; runs = p.findall(q("r"))
    assert len(runs) == 1 and p.find(q("hyperlink")) is None
    addr = text(runs[0])[len("Email: "):].strip()
    assert re.fullmatch(r"[\w.+-]+@[\w.-]+", addr), addr
    runs[0].find(q("t")).text = "Email: "
    used = {int(x.get("Id")[3:]) for x in rels if x.get("Id", "").startswith("rId") and x.get("Id")[3:].isdigit()}
    rid = f"rId{max(used) + 1}"
    etree.SubElement(rels, f"{{{PR}}}Relationship", Id=rid,
                     Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
                     Target=f"mailto:{addr}", TargetMode="External")
    h = etree.Element(q("hyperlink")); h.set(f"{{{R}}}id", rid); h.set(q("history"), "1")
    r = etree.SubElement(h, q("r")); rp = etree.SubElement(r, q("rPr"))
    etree.SubElement(rp, q("rStyle")).set(q("val"), "Hyperlink")
    etree.SubElement(r, q("t")).text = addr
    runs[0].addnext(h)
    log.append(f"email {addr}: hyperlink mailto ({rid})")
else:
    log.append("email: tidak ada (versi anonim), tidak diubah")

new = {"word/document.xml": etree.tostring(doc, xml_declaration=True, encoding="UTF-8", standalone=True),
       "word/_rels/document.xml.rels": etree.tostring(rels, xml_declaration=True, encoding="UTF-8", standalone=True)}
with zipfile.ZipFile(dst, "w") as zout:
    for info in zin.infolist():
        zout.writestr(info, new.get(info.filename, zin.read(info.filename)))
print("\n".join(log))
