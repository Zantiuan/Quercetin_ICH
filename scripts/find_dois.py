# -*- coding: utf-8 -*-
"""Find correct DOIs via Crossref bibliographic search for problematic refs."""
import json
import time
import urllib.parse
import urllib.request

QUERIES = {
    16: "AutoDock Vina improving the speed and accuracy of docking with a new scoring function efficient optimization and multithreading Forli Olson",
    17: "GROMACS high throughput and parallelized molecular dynamics Abraham Murtola Schulz",
    18: "PDB2PQR a pipeline web server and PDB data source for the creation and distribution of enhanced-quality protein PQR files Dolinsky",
    19: "Merck molecular force field I parameterization and validation based on comparisons with simulations and experiment of small organic molecules Halgren",
    23: "DisGeNET a comprehensive platform integrating information on human disease-associated genes and variants Piñero",
    26: "STRING v11 protein-protein association networks with increased coverage enabling characterization of non-experimentally validated protein-protein associations Szklarczyk",
    27: "experimental and computational approaches to estimate solubility and permeability in drug discovery and development settings Lipinski",
    28: "MDTraj a Python package for analyzing molecular dynamics trajectories McGibbon",
    32: "Quercetin and related polyphenols new insights and implications for their bioactivity and bioavailability Kawabata",
    33: "Comparative serum and brain pharmacokinetics of quercetin after oral and nasal administration to rats Manca",
    35: "Targeting KEAP1-Nrf2-SLC7A11 axis to alleviate ferroptosis in neurological diseases by natural products Yuan",
    36: "Regulating Nrf2 activity ubiquitin ligases and signaling molecules in redox homeostasis Hayes Naidu Dinkova-Kostova",
    7: "Quercetin carbon quantum dots dual-target therapy for intracerebral hemorrhage in mice Jia",
    9: "Bardoxolone methyl inhibits ferroptosis through the Keap1 Nrf2 pathway in renal tubular epithelial cells Yoo",
}


def search(query):
    url = ("https://api.crossref.org/works?rows=3&select=title,author,container-title,"
           "volume,issue,page,published-print,published-online,DOI&query.bibliographic="
           + urllib.parse.quote(query))
    req = urllib.request.Request(url, headers={"User-Agent": "CitationVerifier/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))["message"]["items"]


out = {}
for num, q in QUERIES.items():
    print(f"=== [{num}] {q[:70]}")
    try:
        items = search(q)
        for it in items:
            title = (it.get("title") or [""])[0]
            fam = it["author"][0].get("family", "") if it.get("author") else ""
            year = ""
            if it.get("published-print"):
                year = it["published-print"].get("date-parts", [[None]])[0][0]
            elif it.get("published-online"):
                year = it["published-online"].get("date-parts", [[None]])[0][0]
            print(f"    {it.get('DOI')} | {fam} | {year} | {title[:90]}")
        out[num] = [
            {"doi": it.get("DOI"), "title": (it.get("title") or [""])[0],
             "first_author": it["author"][0].get("family", "") if it.get("author") else "",
             "year": year} for it in items
        ]
    except Exception as e:
        print("    ERROR:", str(e)[:80])
    time.sleep(0.3)

with open("find_dois_results.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("done")
