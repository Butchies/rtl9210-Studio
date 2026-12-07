# -*- coding: utf-8 -*-
"""Erzeugt app/data/index.json (Offline-Liste) aus einem Klon von bensuperpc/rtl9210.
Aufruf: python tools/make_index.py PFAD_ZUM_KLON"""
import json, os, sys
root = sys.argv[1]
idx = {d: sorted(os.listdir(os.path.join(root, d))) for d in ("firmware", "configure", "dump")}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app", "data", "index.json")
json.dump(idx, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print({k: len(v) for k, v in idx.items()})
