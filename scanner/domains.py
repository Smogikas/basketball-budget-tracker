#!/usr/bin/env python3
"""One-off helper: count the websites used as sources in the sheet and compare
them with config/sites.json. Run from "Probe sites" (mode: domains).
Prints a table to the log; writes nothing."""
import csv, io, json, os, re, urllib.request
from collections import defaultdict
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHEET = "1Qt4ijFGDmvoLLHb-gCbcAF9KGts6ZC-RHwWzQw68cZI"
TABS = {"CUR": ("269873761", 9, 13), "HB": ("1365128025", 9, 13), "PS": ("207447642", 10, 14)}
SEASON = re.compile(r"\b(\d\d)/(\d\d)\b")


def get(gid):
    url = f"https://docs.google.com/spreadsheets/d/{SHEET}/export?format=csv&gid={gid}"
    return list(csv.reader(io.StringIO(urllib.request.urlopen(url, timeout=120).read().decode("utf-8"))))


def host(u):
    h = urlparse(u.strip()).netloc.lower().split(":")[0]
    for p in ("www.", "m.", "amp.", "mobile."):
        if h.startswith(p):
            h = h[len(p):]
    return h


def base(h):
    parts = h.split(".")
    two = {"co.il", "co.uk", "com.tr", "com.gr", "co.kr", "com.au", "org.il", "co.jp"}
    if len(parts) >= 3 and ".".join(parts[-2:]) in two:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:]) if len(parts) >= 2 else h


sites = json.load(open(os.path.join(ROOT, "config", "sites.json")))
sites = sites if isinstance(sites, list) else sites["sites"]
tracked = {}
for s in sites:
    for k in ("url", "section"):
        if s.get(k):
            tracked[host(s[k])] = (s["name"], s.get("enabled", True))
tracked_base = {base(h): v for h, v in tracked.items()}

stat = defaultdict(lambda: {"cells": 0, "urls": set(), "seasons": set(), "tabs": defaultdict(int), "hosts": set()})
text = defaultdict(int)
total = 0
for tab, (gid, c0, c1) in TABS.items():
    rows = get(gid)
    season = "26/27"
    for r in rows:
        if tab == "HB" and r and len(r) > 1 and r[1] and not any(r[2:6]):
            m = SEASON.search(r[1])
            if m:
                season = m.group(0)
        if len(r) < 4 or not r[3] if tab != "PS" else len(r) < 7 or not r[2]:
            continue
        s = r[6] if tab == "PS" else season
        for c in r[c0:c1]:
            c = c.strip()
            if not c:
                continue
            total += 1
            if c.lower().startswith("http"):
                h = host(c)
                b = base(h)
                key = h if h in tracked else b
                st = stat[key]
                st["cells"] += 1
                st["urls"].add(c.split("#")[0])
                st["seasons"].add(s)
                st["tabs"][tab] += 1
                st["hosts"].add(h)
            else:
                text[c[:40]] += 1


def recent(seasons):
    return sum(1 for s in seasons if SEASON.match(s or "") and int(s[:2]) >= 24 and int(s[:2]) < 50)


print("TOTAL source cells", total)
rows = []
for k, st in stat.items():
    t = tracked.get(k) or tracked_base.get(base(k))
    rows.append((st["cells"], k, t, st))
rows.sort(reverse=True, key=lambda x: x[0])
print("== TRACKED")
for cells, k, t, st in rows:
    if t:
        print(f"T\t{k}\t{t[0]}{'' if t[1] else ' (paused)'}\tcells={cells}\tarticles={len(st['urls'])}\trecent24+={recent(st['seasons'])}\t{dict(st['tabs'])}")
print("== UNTRACKED")
for cells, k, t, st in rows:
    if not t and cells >= 3:
        ss = sorted(st["seasons"], key=lambda s: (int(s[:2]) + (100 if int(s[:2]) < 50 else 0)) if SEASON.match(s or "") else 0)
        print(f"U\t{k}\tcells={cells}\tarticles={len(st['urls'])}\tseasons={len(ss)}\t{ss[:1]}..{ss[-1:]}\trecent24+={recent(st['seasons'])}\t{dict(st['tabs'])}\thosts={sorted(st['hosts'])[:3]}\tex={sorted(st['urls'])[-1][:110]}")
print("== TEXT (non-link) top")
for k, v in sorted(text.items(), key=lambda x: -x[1])[:40]:
    print(f"X\t{v}\t{k}")
