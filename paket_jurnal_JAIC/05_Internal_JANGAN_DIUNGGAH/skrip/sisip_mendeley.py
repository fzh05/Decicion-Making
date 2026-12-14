"""Bungkus sitasi dan daftar pustaka naskah dengan field berformat Mendeley.

Format mengikuti template JAIC: field "ADDIN CSL_CITATION {...}" dan
"ADDIN Mendeley Bibliography CSL_BIBLIOGRAPHY". Teks yang tampak tidak diubah.

Pakai: sisip_mendeley.py <masuk.docx> <pustaka.ris> <keluar.docx>
"""
import copy
import json
import re
import sys
import uuid

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

SCHEMA = "https://github.com/citation-style-language/schema/raw/master/csl-citation.json"
# E3S Web of Conferences ditulis seperti jurnal di naskah, jadi diperlakukan begitu.
TIPE = {"JOUR": "article-journal", "CPAPER": "paper-conference", "CONF": "paper-conference",
        "GOVDOC": "report", "RPRT": "report"}  # CONF/RPRT: RIS sejak 8 Des 2026; CPAPER/GOVDOC: RIS lama


def baca_ris(path):
    daftar, cur = [], {}
    for baris in open(path, encoding="utf-8-sig"):
        m = re.match(r"^([A-Z][A-Z0-9])  - ?(.*)$", baris.rstrip("\r\n"))
        if not m:
            continue
        k, v = m.group(1), m.group(2).strip()
        if k == "ER":
            daftar.append(cur)
            cur = {}
        else:
            cur.setdefault(k, []).append(v)
    return daftar


def orang(nama, lembaga):
    if lembaga:
        family, given = nama.rstrip(", "), ""
    elif "," in nama:
        family, given = [s.strip() for s in nama.split(",", 1)]
    else:
        family, given = nama.strip(), ""
    return {"dropping-particle": "", "family": family, "given": given,
            "non-dropping-particle": "", "parse-names": False, "suffix": ""}


def teks(p):
    return "".join((t.text or "") for t in p.iter(qn("w:t")))


def rata(s):
    s = s.replace("’", "'").replace("‘", "'").replace("‐", "-")
    return re.sub(r"\s+", " ", s).lower()


def item_csl(e, par):
    ty = e["TY"][0]
    judul = e["TI"][0]
    d = {"author": [orang(a, ty in ("GOVDOC", "RPRT")) for a in e["AU"]], "id": "ITEM-1",
         "issued": {"date-parts": [[e["PY"][0]]]}, "title": judul,
         "type": TIPE[ty]}
    if ty in ("CPAPER", "CONF") and e["T2"][0] == "E3S Web of Conferences":
        d["type"] = "article-journal"
    if "T2" in e:
        d["container-title"] = e["T2"][0]
        m = re.search(r",”\s*(?:in\s+)?(.+?),\s*(?:vol\.\s|\d{4},)", par)
        assert m, "nama singkat tidak terbaca: " + par[:80]
        d["container-title-short"] = d["journalAbbreviation"] = m.group(1)
    for ris, csl in (("VL", "volume"), ("IS", "issue"), ("DO", "DOI"),
                     ("UR", "URL"), ("CY", "publisher-place")):
        if ris in e:
            d[csl] = e[ris][0]
    if "SP" in e:
        d["page"] = e["SP"][0] + ("-" + e["EP"][0] if "EP" in e else "")
    if ty in ("GOVDOC", "RPRT"):
        m = re.search(r"\((revoked by [^)]*)\)", par)
        if m:
            d["title"] = judul + " (" + m.group(1) + ")"
        m = re.search(r"Accessed: Dec\. (\d+), (\d{4})", par)
        if m:
            d["accessed"] = {"date-parts": [[m.group(2), "12", m.group(1)]]}
    # pastikan entri RIS memang pustaka bernomor ini
    assert rata(judul) in rata(par), "judul tidak cocok: " + par[:80]
    if "DO" in e:
        assert e["DO"][0].lower() in par.lower(), "DOI tidak cocok: " + par[:80]
    return d


def run_baru(rpr, anak, hasil=False):
    r = OxmlElement("w:r")
    if rpr is not None:
        r.append(copy.deepcopy(rpr))
    r.append(anak)
    return r


def fld(jenis, kunci=False):
    c = OxmlElement("w:fldChar")
    c.set(qn("w:fldCharType"), jenis)
    if kunci:
        c.set(qn("w:fldLock"), "1")
    return c


def instr(s):
    t = OxmlElement("w:instrText")
    t.set(qn("xml:space"), "preserve")
    t.text = s
    return t


def main(masuk, ris, keluar):
    d = docx.Document(masuk)
    body = d.element.body
    paras = list(body.iter(qn("w:p")))
    sebelum = [teks(p) for p in paras]
    assert not list(body.iter(qn("w:instrText"))) or not any(
        "CSL_" in (i.text or "") for i in body.iter(qn("w:instrText"))), "sudah berisi field"
    iref = [i for i, p in enumerate(paras) if teks(p).strip() == "REFERENCES"]
    assert len(iref) == 1
    iref = iref[0]
    entri = baca_ris(ris)
    pustaka = [p for p in paras[iref + 1:] if re.match(r"\[\d+\]", teks(p))]
    assert len(pustaka) == len(entri), (len(pustaka), len(entri))
    for n, p in enumerate(pustaka, 1):
        assert teks(p).startswith("[%d]" % n)
    items = [item_csl(e, teks(p)) for e, p in zip(entri, pustaka)]

    jumlah, dikutip = 0, []
    for p in paras[:iref]:
        for r in list(p.iter(qn("w:r"))):
            t = "".join((x.text or "") for x in r.findall(qn("w:t")))
            m = re.fullmatch(r"\[(\d+)\]", t)
            if not m:
                assert not re.search(r"\[\d+\]", t), "sitasi menyatu dengan teks: " + t
                continue
            n = int(m.group(1))
            it = items[n - 1]
            kunci = it.get("DOI") or it["title"]
            data = {"citationItems": [{"id": "ITEM-1", "itemData": it, "uris": [
                        "http://www.mendeley.com/documents/?uuid=%s" % uuid.uuid5(uuid.NAMESPACE_URL, kunci)]}],
                    "mendeley": {"formattedCitation": t, "plainTextFormattedCitation": t,
                                 "previouslyFormattedCitation": t},
                    "properties": {"noteIndex": 0}, "schema": SCHEMA}
            rpr = r.find(qn("w:rPr"))
            kode = "ADDIN CSL_CITATION " + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
            for baru in (run_baru(rpr, fld("begin", True)), run_baru(rpr, instr(kode)),
                         run_baru(rpr, fld("separate"))):
                r.addprevious(baru)
            r.addnext(run_baru(rpr, fld("end")))
            jumlah += 1
            dikutip.append(n)
    assert sorted(set(dikutip)) == list(range(1, len(entri) + 1)), sorted(set(dikutip))

    awal, akhir = pustaka[0], pustaka[-1]
    r0 = awal.find(qn("w:r"))
    rpr = r0.find(qn("w:rPr"))
    for baru in (run_baru(rpr, fld("begin", True)),
                 run_baru(rpr, instr("ADDIN Mendeley Bibliography CSL_BIBLIOGRAPHY ")),
                 run_baru(rpr, fld("separate"))):
        r0.addprevious(baru)
    akhir.append(run_baru(rpr, fld("end")))
    d.save(keluar)

    # periksa hasil dari berkas yang tersimpan
    h = docx.Document(keluar)
    P = list(h.element.body.iter(qn("w:p")))
    assert [teks(p) for p in P] == sebelum, "teks yang tampak berubah"
    tumpuk, hasil_field = [], []
    for el in h.element.body.iter(qn("w:fldChar"), qn("w:instrText"), qn("w:t")):
        if el.tag == qn("w:fldChar"):
            j = el.get(qn("w:fldCharType"))
            if j == "begin":
                tumpuk.append({"kode": "", "hasil": "", "pisah": False})
            elif j == "separate":
                tumpuk[-1]["pisah"] = True
            else:
                hasil_field.append(tumpuk.pop())
        elif tumpuk and el.tag == qn("w:instrText"):
            tumpuk[-1]["kode"] += el.text or ""
        elif tumpuk and tumpuk[-1]["pisah"]:
            tumpuk[-1]["hasil"] += el.text or ""
    assert not tumpuk, "field tidak tertutup"
    sit = [f for f in hasil_field if f["kode"].startswith("ADDIN CSL_CITATION ")]
    bib = [f for f in hasil_field if "CSL_BIBLIOGRAPHY" in f["kode"]]
    for f in sit:
        j = json.loads(f["kode"][len("ADDIN CSL_CITATION "):])
        assert j["mendeley"]["formattedCitation"] == f["hasil"]
        n = int(f["hasil"][1:-1])
        assert j["citationItems"][0]["itemData"]["title"] == items[n - 1]["title"]
    assert len(sit) == jumlah and len(bib) == 1
    assert bib[0]["hasil"].startswith("[1]") and "[%d]" % len(entri) in bib[0]["hasil"]
    print("field sitasi:", jumlah, "| pustaka berbeda:", len(set(dikutip)),
          "| field daftar pustaka:", len(bib), "| teks tampak: identik")


if __name__ == "__main__":
    main(*sys.argv[1:4])
