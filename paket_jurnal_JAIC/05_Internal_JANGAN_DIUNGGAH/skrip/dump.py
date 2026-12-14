import sys, docx
from docx.oxml.ns import qn
d = docx.Document(sys.argv[1])
def tx(p):
    return ''.join((e.text or '') if e.tag in (qn('w:t'), qn('m:t')) else ('\\t' if e.tag == qn('w:tab') and e.getparent().tag == qn('w:r') else ('[IMG]' if e.tag == qn('a:blip') else '')) for e in p.iter())
for c in d.element.body.iterchildren():
    if c.tag == qn('w:p'):
        if tx(c).strip(): print(tx(c))
    elif c.tag == qn('w:tbl'):
        for r in c.findall(qn('w:tr')): print('  | ' + ' | '.join(' '.join(tx(p) for p in x.findall('.//' + qn('w:p'))) for x in r.findall(qn('w:tc'))))
