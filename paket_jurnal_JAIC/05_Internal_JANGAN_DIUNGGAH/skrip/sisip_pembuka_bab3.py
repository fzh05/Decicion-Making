"""Sisipkan paragraf pembuka setelah judul "RESULT AND DISCUSSION", sebelum Subbab 3.1 (permintaan pengguna, 9 Des 2026).

Pakai: python sisip_pembuka_bab3.py <masuk.docx> <keluar.docx>
Format mengikuti paragraf pembuka Bab 2 (indentasi baris pertama 720, tanpa format run).
Hanya word/document.xml yang ditulis ulang; field Mendeley dan bagian lain tidak disentuh.
"""
import sys
import zipfile

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
q = lambda t: f"{{{W}}}{t}"
teks = lambda e: "".join(t.text or "" for t in e.iter(q("t")))

PEMBUKA = ("This section presents and discusses the results. Section 3.1 describes the data, Section 3.2 compares the "
           "three models with the two baselines on the validation and test sets, Section 3.3 examines per-class "
           "performance and the confusion matrices, Section 3.4 discusses the effect of distribution differences "
           "between periods, Section 3.5 reports feature importance, and Sections 3.6 and 3.7 compare the results "
           "with previous studies and describe the limitations.")


def main(src, dst):
    zin = zipfile.ZipFile(src)
    doc = etree.fromstring(zin.read("word/document.xml"))
    body = doc.find(q("body"))
    P = list(body.iter(q("p")))
    assert not any(teks(p) == PEMBUKA for p in P), "paragraf pembuka sudah ada"
    h = [p for p in P if teks(p).strip() == "RESULT AND DISCUSSION"
         and p.find(f"{q('pPr')}/{q('pStyle')}") is not None
         and p.find(f"{q('pPr')}/{q('pStyle')}").get(q("val")) == "Heading1"]
    assert len(h) == 1
    nxt = h[0].getnext()
    assert teks(nxt).strip() == "3.1.Data Characteristics", teks(nxt)
    p = etree.Element(q("p"))
    ppr = etree.SubElement(p, q("pPr"))
    ind = etree.SubElement(ppr, q("ind"))
    ind.set(q("firstLine"), "720")
    r = etree.SubElement(p, q("r"))
    t = etree.SubElement(r, q("t"))
    t.text = PEMBUKA
    h[0].addnext(p)
    data = etree.tostring(doc, xml_declaration=True, encoding="UTF-8", standalone=True)
    with zipfile.ZipFile(dst, "w") as zout:
        for info in zin.infolist():
            zout.writestr(info, data if info.filename == "word/document.xml" else zin.read(info.filename))
    print("paragraf pembuka Bab 3 disisipkan (%d kata)" % len(PEMBUKA.split()))


if __name__ == "__main__":
    main(*sys.argv[1:3])
