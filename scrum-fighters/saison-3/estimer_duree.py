#!/usr/bin/env python3
"""Durée estimée d'un script en Markdown (plans « ### Plan », répliques « - **NOM** … : »). Usage : estimer_duree.py script.md …"""
import re, sys
for f in sys.argv[1:]:
    t = open(f, encoding='utf-8').read().split('## Notes de')[0]; n = c = 0; s = 0
    P = re.split(r'\n### Plan ', t)[1:]
    for p in P:
        L = re.findall(r'^- \*\*[^*]+\*\*(?: \([^)]*\))? : (.+)$', p, re.M); n += len(L); c += sum(map(len, L))
        s += max(3.5, sum(len(x) / 15 + .55 for x in L) + 1.6)
    print(f"{f.split('/')[-1]} : {len(P)} plans, {n} répliques, {c} caractères, ≈ {s / 60:.1f} min")
