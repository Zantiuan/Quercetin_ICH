# -*- coding: utf-8 -*-
"""Query Crossref for correct DOIs / metadata for problematic references.
Two modes:
  1) exact DOI lookup (to confirm candidate DOIs)
  2) bibliographic search (to find DOIs for refs whose DOI is invalid/wrong)
"""
import json
import time
import urllib.request
import urllib.parse

UA = {"User-Agent": "CitationVerifier/1.0 (mailto:verifier@example.com)"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def show_work(w, tag=""):
    title = (w.get("title") or [""])[0]
    authors = w.get("author", [])
    fam = authors[0].get("family", "") if authors else ""
    journal = (w.get("container-title") or [""])[0]
    yr = ""
    if w.get("published-print"):
        yr = w["published-print"].get("date-parts", [[None]])[0][0]
    elif w.get("published-online"):
        yr = w["published-online"].get("date-parts", [[None]])[0][0]
    print(f"  [{tag}] DOI={w.get('DOI')}")
    print(f"        title={title[:95]}")
    print(f"        {fam} | {journal} | {yr} | vol={w.get('volume')} "
          f"iss={w.get('issue')} pp={w.get('page') or w.get('article-number')}")


print("=== A. exact DOI confirmations ===")
doi_checks = [
    ("17 GROMACS/SoftwareX", "10.1016/j.softx.2015.06.001"),
    ("18 PDB2PQR", "10.1093/nar/gkh381"),
    ("23 DisGeNET", "10.1093/nar/gkw943"),
    ("26 STRINGv11", "10.1093/nar/gky1131"),
    ("32 Kawabata", "10.1039/c4fo01178c"),
    ("36 Hayes TIBS", "10.1016/j.tibs.2024.12.010"),
]
for tag, doi in doi_checks:
    try:
        msg = get("https://api.crossref.org/works/" + urllib.parse.quote(doi))["message"]
        show_work(msg, tag)
    except Exception as e:
        print(f"  [{tag}] {doi} -> ERROR {e}")
    time.sleep(0.3)

print()
print("=== B. bibliographic searches ===")
queries = [
    ("16 AutoDock Vina",
     "AutoDock Vina improving the speed and accuracy of docking with a new scoring function efficient optimization multithreading"),
    ("19 MMFF94",
     "Merck molecular force field I basis form scope parameterization performance MMFF94 Halgren"),
    ("27 Lipinski",
     "Experimental and computational approaches to estimate solubility and permeability in drug discovery and development settings Lipinski"),
    ("28 MDTraj",
     "MDTraj a Python package for analyzing molecular dynamics trajectories McGibbon"),
    ("33 Manca quercetin PK",
     "Comparative serum and brain pharmacokinetics of quercetin after oral and nasal administration to rats"),
    ("35 Yuan KEAP1 axis",
     "Targeting KEAP1 Nrf2 SLC7A11 axis to alleviate ferroptosis in neurological diseases by natural products"),
]
for tag, q in queries:
    print(f"--- {tag} ---")
    url = "https://api.crossref.org/works?rows=4&query.bibliographic=" + urllib.parse.quote(q)
    try:
        items = get(url)["message"]["items"]
        for w in items:
            show_work(w)
    except Exception as e:
        print(f"  ERROR {e}")
    time.sleep(0.3)
