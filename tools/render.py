#!/usr/bin/env python3
"""python3 render.py DIR full   |  python3 render.py DIR peek t1 t2 ..."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__)); from engine import render
d = sys.argv[1]; S = json.load(open(f"{d}/S.json"))
if sys.argv[2] == "peek": render(d, S["end"], [float(x) for x in sys.argv[3:]])
else: render(d, S["end"])
