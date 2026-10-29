#!/usr/bin/env python3
"""Align v2.1 of the requirements document with the exec summary: G6 is a blocker, G11 is an
architectural requirement, and Section 20.9 starts with the blockers.

Usage: doc-v21-align.py <v2.1.docx>   (edits in place)
"""
import sys

import docx
from docx.text.paragraph import Paragraph

path = sys.argv[1]
d = docx.Document(path)


def set_text(p, text):
    p.runs[0].text = text
    for r in p.runs[1:]:
        r._r.getparent().remove(r._r)


gaps = next(t for t in d.tables if t.rows[0].cells[0].text == "Gap")
priority = {"G6": "Blocker", "G11": "Required (architectural)"}
for row in gaps.rows:
    gap = row.cells[0].text
    if gap in priority:
        set_text(row.cells[3].paragraphs[0], priority[gap])
        priority.pop(gap)
if priority:
    sys.exit("gap rows not found: %s" % priority)

P = [Paragraph(e, d) for e in d.element.body.iterchildren() if e.tag.endswith('}p')]
note = next(p for p in P if p.text.startswith("G9 to G11 and B1 were added in v2.1"))
set_text(note, "G9 to G11 and B1 were added in v2.1 from prototype testing. B numbers are product bugs. Blockers "
               "(G1 to G4 and G6) are needed for a supported product. G11 is architectural too: it is needed "
               "before tenants can apply filters and QoS.")
step = next(p for p in P if p.text.startswith("Review Sections 20.5, 20.6 and 20.10"))
set_text(step, "Review Sections 20.5, 20.6 and 20.10 with the Nokia EDA services and core teams. Start with the "
               "blockers, G1 to G4 and G6, to decide whether Nokia takes the concept forward natively. Then agree "
               "ownership of G5 and G7 to G11.")
d.save(path)
print("saved", path)
