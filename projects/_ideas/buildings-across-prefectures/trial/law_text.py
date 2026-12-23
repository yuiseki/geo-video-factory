"""e-Gov 法令 API の XML から条文を読む。python3 -I law_text.py <xml> <条の番号、または /語>"""
import re, sys
import xml.etree.ElementTree as E
r = E.parse(sys.argv[1]).getroot()
q = sys.argv[2]
for a in r.iter("Article"):
    t = re.sub(r"\s+", "", "".join(a.itertext()))
    if a.get("Num") == q or (q[0] == "/" and re.search(q[1:], t)):
        print(a.get("Num"), t[:1500], "\n")
