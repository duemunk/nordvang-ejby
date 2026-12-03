#!/usr/bin/env python3
"""Tjekker, at alle links i data/ stadig virker.

Brug:
    python3 scripts/tjek_links.py

Åben Dagsorden giver punkterne nye adresser, når referatet udgives, så et link til en
dagsorden kan gå i stykker bagefter. Kør scriptet ved hver opdatering. Det kræver net og
kører derfor ikke på GitHub.
"""

import concurrent.futures
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ["sager.json", "skolebestyrelse.json", "principper.json", "links.json", "overblik.md"]


def find_links():
    links = set()
    for name in FILES:
        text = (ROOT / "data" / name).read_text(encoding="utf-8")
        links.update(re.findall(r'https://[^\s"\)\]]+', text))
    return sorted(links)


def check(url):
    request = urllib.request.Request(url, headers={"User-Agent": "nordvang-ejby"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            final = response.geturl()
            if "/error" in final:
                return url, f"sender videre til {final}"
            return url, None
    except urllib.error.HTTPError as error:
        return url, f"HTTP {error.code}"
    except (urllib.error.URLError, TimeoutError) as error:
        return url, f"kan ikke nås ({error})"


def main():
    links = find_links()
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        broken = [(url, problem) for url, problem in pool.map(check, links) if problem]
    if broken:
        print(f"{len(broken)} af {len(links)} links virker ikke:")
        for url, problem in broken:
            print(f"- {url}: {problem}")
        return 1
    print(f"Alle {len(links)} links virker.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
