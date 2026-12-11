# -*- coding: utf-8 -*-
"""PubMed verification for refs 9, 18, 33, 35 + full Crossref record for ref 33 candidate."""
import json
import time
import urllib.request
import urllib.parse

UA = {"User-Agent": "CitationVerifier/1.0 (mailto:verifier@example.com)"}


def get(url, retries=4):
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < retries - 1:
                time.sleep(6 * (i + 1))
                continue
            raise


def pm_search(term):
    url = ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed"
           "&retmax=3&retmode=json&term=" + urllib.parse.quote(term))
    return get(url)["esearchresult"]["idlist"]


def pm_summary(pmid):
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id={pmid}"
    data = get(url)["result"][pmid]
    auths = ", ".join(a["name"] for a in data.get("authors", [])[:4])
    return {
        "pmid": pmid,
        "title": data.get("title"),
        "authors": auths,
        "journal": data.get("fulljournalname"),
        "pubdate": data.get("pubdate"),
        "volume": data.get("volume"),
        "issue": data.get("issue"),
        "pages": data.get("pages"),
        "doi": next((a["value"] for a in data.get("articleids", []) if a["idtype"] == "doi"), None),
    }


checks = {
    "REF 9 (Yoo bardoxolone MMR)": "Bardoxolone methyl ferroptosis Keap1 Nrf2",
    "REF 18 (Dolinsky PDB2PQR)": "PDB2PQR",
    "REF 33 (quercetin brain PK rats)": "quercetin brain pharmacokinetics nasal rats",
    "REF 35 (Yuan KEAP1 axis Antioxidants)": "KEAP1 Nrf2 SLC7A11 ferroptosis neurological natural products",
}
for tag, term in checks.items():
    print(f"--- {tag} ---")
    try:
        ids = pm_search(term)
        if not ids:
            print("  NO PubMed RESULTS")
        for pid in ids:
            s = pm_summary(pid)
            print(f"  PMID {s['pmid']}: {s['title'][:100]}")
            print(f"    {s['authors']} | {s['journal']} | {s['pubdate']} | "
                  f"vol={s['volume']} iss={s['issue']} pp={s['pages']} DOI={s['doi']}")
    except Exception as e:
        print(f"  ERROR {e}")
    time.sleep(0.4)

print()
print("=== Crossref full record: 10.3390/pharmaceutics15082036 (ref 33 candidate) ===")
msg = get("https://api.crossref.org/works/10.3390/pharmaceutics15082036")["message"]
print("title:", (msg.get("title") or [""])[0])
print("authors:", "; ".join(f"{a.get('family')}, {a.get('given','')}" for a in msg.get("author", [])))
print("journal:", (msg.get("container-title") or [""])[0])
print("vol/iss/pp:", msg.get("volume"), msg.get("issue"), msg.get("page"))
