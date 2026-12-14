"""Buat versi tanpa field Mendeley (untuk _final.docx) dari naskah _mendeley.

Pakai: python lepas_field_mendeley.py <naskah_mendeley.docx> <keluar.docx>
Run kendali field ADDIN CSL_CITATION dan ADDIN Mendeley Bibliography (begin, instrText, separate, end) dihapus;
teks hasil field (sitasi [n] dan daftar pustaka) tetap. Hanya word/document.xml yang ditulis ulang.
"""
import sys
import zipfile

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
q = lambda t: f"{{{W}}}{t}"
teks = lambda e: "".join(t.text or "" for t in e.iter(q("t")))


def main(src, dst):
    zin = zipfile.ZipFile(src)
    doc = etree.fromstring(zin.read("word/document.xml"))
    sebelum = [teks(p) for p in doc.iter(q("p"))]
    tumpuk, buang, n = [], [], {"sitasi": 0, "pustaka": 0}
    for r in list(doc.find(q("body")).iter(q("r"))):
        fc, it = r.find(q("fldChar")), r.find(q("instrText"))
        if fc is None and it is None:
            continue
        isi = [etree.QName(c).localname for c in r if etree.QName(c).localname != "rPr"]
        assert len(isi) == 1, isi  # run kendali hanya berisi satu fldChar atau instrText
        if fc is not None and fc.get(q("fldCharType")) == "begin":
            tumpuk.append({"runs": [r], "kode": ""})
        elif it is not None:
            tumpuk[-1]["runs"].append(r)
            tumpuk[-1]["kode"] += it.text or ""
        elif fc.get(q("fldCharType")) == "separate":
            tumpuk[-1]["runs"].append(r)
        else:
            f = tumpuk.pop()
            f["runs"].append(r)
            kode = f["kode"].strip()
            if kode.startswith("ADDIN CSL_CITATION"):
                n["sitasi"] += 1
                buang += f["runs"]
            elif kode.startswith("ADDIN Mendeley Bibliography"):
                n["pustaka"] += 1
                buang += f["runs"]
    assert not tumpuk, "field tidak tertutup"
    for r in buang:
        r.getparent().remove(r)
    assert [teks(p) for p in doc.iter(q("p"))] == sebelum, "teks tampak berubah"
    data = etree.tostring(doc, xml_declaration=True, encoding="UTF-8", standalone=True)
    with zipfile.ZipFile(dst, "w") as zout:
        for info in zin.infolist():
            zout.writestr(info, data if info.filename == "word/document.xml" else zin.read(info.filename))
    print(f"field dilepas: {n['sitasi']} sitasi, {n['pustaka']} daftar pustaka; teks tampak identik")


if __name__ == "__main__":
    main(*sys.argv[1:3])
