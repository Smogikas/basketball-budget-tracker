#!/usr/bin/env python3
"""One-off helper: print the main text of each article in config/probe_urls.txt
(as the scanner reads it). Run from "Probe sites" (mode: text)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scan import Fetcher, read_article  # noqa: E402
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f = Fetcher()
for url in open(os.path.join(ROOT, "config", "probe_urls.txt")).read().split():
    print("=====", url, flush=True)
    try:
        title, published, text = read_article(f, url)
        print("TITLE", title, "|", published)
        for line in text[:6000].splitlines():
            if line.strip():
                print("TXT", line.strip(), flush=True)
        r = f.get(url)
        soup = BeautifulSoup(r.text, "lxml")
        for t in soup.find_all("table"):
            for tr in t.find_all("tr"):
                print("TABLE", " | ".join(c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])))
        for li in soup.select("article li, .article li, .content li, .post li"):
            txt = li.get_text(" ", strip=True)
            if any(ch.isdigit() for ch in txt) and len(txt) < 200:
                print("LI", txt)
        for img in soup.select("article img, .article img, .content img"):
            if img.get("alt") or img.get("src"):
                print("IMG", (img.get("alt") or "")[:120], img.get("src", "")[:160])
    except Exception as e:
        print("ERROR", e, flush=True)
