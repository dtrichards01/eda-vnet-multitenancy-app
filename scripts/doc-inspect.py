#!/usr/bin/env python3
"""List the body of a .docx in order: paragraphs (index, style, text) and tables (index, size, cells).

With --runs P006,T04, print the run formatting of those paragraphs or table cells instead.
"""
import sys

import docx
from docx.table import Table
from docx.text.paragraph import Paragraph

path = sys.argv[1]
d = docx.Document(path)


def runs(p):
    return " ".join("[%s%s%s]%r" % ("b" if r.bold else "", "i" if r.italic else "",
                                    r.font.size.pt if r.font.size else "", r.text[:40]) for r in p.runs)


if len(sys.argv) > 3 and sys.argv[2] == "--runs":
    want = sys.argv[3].split(",")
    paras = [Paragraph(e, d) for e in d.element.body.iterchildren() if e.tag.endswith('}p')]
    for w in want:
        if w.startswith("P"):
            print(w, paras[int(w[1:])].style.name, runs(paras[int(w[1:])]))
        else:
            t = d.tables[int(w[1:])]
            for r, row in enumerate(t.rows[:3]):
                for c, cell in enumerate(row.cells):
                    for p in cell.paragraphs:
                        print(w, r, c, p.style.name, runs(p))
    sys.exit(0)

pi = ti = 0
for el in d.element.body.iterchildren():
    tag = el.tag.split('}')[1]
    if tag == 'p':
        p = Paragraph(el, d)
        print(f"P{pi:03d} [{p.style.name}] {p.text[:160]}")
        pi += 1
    elif tag == 'tbl':
        t = Table(el, d)
        print(f"T{ti:02d} {len(t.rows)}x{len(t.columns)} style={t.style.name if t.style else None}")
        for r, row in enumerate(t.rows):
            print(f"   r{r}: " + " | ".join(c.text[:60].replace('\n', ' / ') for c in row.cells))
        ti += 1
for s in d.sections:
    for p in s.header.paragraphs + s.footer.paragraphs:
        if p.text.strip():
            print("HDR/FTR:", p.text)
