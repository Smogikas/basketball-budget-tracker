#!/usr/bin/env python3
"""One-off helper: print the main text of each article in config/probe_urls.txt
(as the scanner reads it). Run from "Probe sites" (mode: text)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scan import Fetcher, read_article  # noqa: E402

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
    except Exception as e:
        print("ERROR", e, flush=True)
