#!/usr/bin/env python3
"""Probe helper: show the structure of each sitemap in config/probe_urls.txt
(child sitemaps, how many links, sample links and dates)."""
import os, sys, re
import requests
from bs4 import BeautifulSoup
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scan import USER_AGENT, bounded_get  # noqa: E402
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = requests.Session(); S.headers.update({"User-Agent": USER_AGENT})

def show(url, depth=0):
    pad = "  " * depth
    try:
        r = bounded_get(S, url, budget=25, max_bytes=15_000_000)
    except Exception as e:
        print(f"{pad}SM {url} ERROR {str(e)[:120]}"); return
    soup = BeautifulSoup(r.content, "xml")
    kids = soup.find_all("sitemap"); urls = soup.find_all("url")
    print(f"{pad}SM {url} status {r.status_code} children {len(kids)} urls {len(urls)}")
    if kids:
        locs = [(k.find('loc').text.strip(), (k.find('lastmod').text if k.find('lastmod') else '')) for k in kids]
        for l in locs[:6] + ([("...", "")] if len(locs) > 12 else []) + locs[-6:]:
            print(f"{pad}  CHILD {l[0]} {l[1]}")
        if depth == 0:
            for l in [locs[0], locs[len(locs)//2], locs[-1]]:
                show(l[0], depth + 1)
    for u in urls[:3] + urls[-2:]:
        d = u.find(["lastmod", "publication_date"])
        print(f"{pad}  URL {u.find('loc').text.strip()} {d.text if d else ''}")

for line in open(os.path.join(ROOT, "config", "probe_urls.txt")):
    if line.strip(): show(line.strip())
