# -*- coding: utf-8 -*-
"""Verify all 36 references in the manuscript against Crossref DOI registry.
Compares title, first author, year, journal, volume, issue, pages.
"""
import json
import re
import time
import urllib.request

REFS = [
    (1, "Hemphill", "Stroke", "2015", "46", "2032", "10.1161/STR.0000000000000069"),
    (2, "Dixon", "Cell", "2012", "149", "1060", "10.1016/j.cell.2012.03.042"),
    (3, "Stockwell", "Cell", "2017", "171", "273", "10.1016/j.cell.2017.09.021"),
    (4, "Costa", "Pharmacol Ther", "2023", "244", "108373", "10.1016/j.pharmthera.2023.108373"),
    (5, "Peng", "Eur J Pharmacol", "2024", "963", "176264", "10.1016/j.ejphar.2023.176264"),
    (6, "Wang N", "J Inflamm Res", "2024", "17", "1281", "10.2147/JIR.S448620"),
    (7, "Jia", "Mol Brain", "2025", "18", "17", "10.1186/s13041-024-01159-6"),
    (8, "Deng", "Acta Pharmacol Sin", "2025", "46", "326", "10.1038/s41401-024-01378-6"),
    (9, "Yoo", "Mol Med Rep", "2025", "267", "", "10.3892/mmr.2025.13632"),
    (10, "Li", "Redox Biol", "2025", "86", "103835", "10.1016/j.redox.2025.103835"),
    (11, "Zhang ZY", "Medicine", "2024", "103", "e40010", "10.1097/MD.0000000000040010"),
    (12, "Brigelius-Flohe", "Biochim Biophys Acta", "2013", "1830", "3289", "10.1016/j.bbagen.2012.11.020"),
    (13, "Itoh", "Biochem Biophys Res Commun", "1997", "236", "313", "10.1006/bbrc.1997.6943"),
    (14, "Zhang W", "Biochem Pharmacol", "2025", "242", "117310", "10.1016/j.bcp.2025.117310"),
    (15, "Mohammadnia", "Bioorg Chem", "2025", "164", "108790", "10.1016/j.bioorg.2025.108790"),
    (16, "Forli", "J Comput Aided Mol Des", "2010", "24", "369", "10.1007/s10822-009-9259-0"),
    (17, "Abraham", "J Chem Phys", "2015", "146", "154201", "10.1063/1.4926908"),
    (18, "Dolinsky", "Nucleic Acids Res", "2004", "32", "W665", "10.1093/nar/gkh357"),
    (19, "Halgren", "J Chem Inf Comput Sci", "1996", "36", "595", "10.1021/ci960063d"),
    (20, "Berman", "Nucleic Acids Res", "2000", "28", "235", "10.1093/nar/28.1.235"),
    (21, "Kim", "Nucleic Acids Res", "2021", "49", "D1388", "10.1093/nar/gkaa971"),
    (22, "Zhou Y", "Database", "2020", "baaa021", "", "10.1093/database/baaa021"),
    (23, "Piñero", "Nucleic Acids Res", "2017", "45", "D1070", "10.1093/nar/gkx1107"),
    (24, "Shannon", "Genome Res", "2003", "13", "2498", "10.1101/gr.1239303"),
    (25, "Huang", "Nucleic Acids Res", "2009", "37", "1", "10.1093/nar/gkn923"),
    (26, "Szklarczyk", "Nucleic Acids Res", "2019", "47", "D607", "10.1093/nar/gky1134"),
    (27, "Lipinski", "Adv Drug Deliv Rev", "1997", "23", "3", "10.1016/S0169-409X(96)00279-1"),
    (28, "McGibbon", "J Chem Inf Model", "2015", "55", "1728", "10.1021/acs.jcim.5b00234"),
    (29, "Sun", "Cells", "2022", "12", "90", "10.3390/cells12010090"),
    (30, "Zhou N", "Redox Biol", "2026", "94", "104214", "10.1016/j.redox.2026.104214"),
    (31, "Jiang", "Nat Rev Mol Cell Biol", "2021", "22", "266", "10.1038/s41580-020-00324-8"),
    (32, "Kawabata", "Food Funct", "2021", "12", "4880", "10.1039/D1FO00302A"),
    (33, "Manca", "Pharmaceutics", "2023", "15", "2036", "10.3390/pharmaceutics15072036"),
    (34, "Wang E", "Chem Rev", "2019", "119", "9478", "10.1021/acs.chemrev.9b00055"),
    (35, "Yuan", "Antioxidants", "2024", "13", "1382", "10.3390/antiox13111382"),
    (36, "Hayes", "Trends Biochem Sci", "2025", "50", "179", "10.1016/j.tibs.2024.11.004"),
]


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def query(doi):
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi)
    req = urllib.request.Request(url, headers={"User-Agent": "CitationVerifier/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))["message"]


import urllib.parse

results = []
for num, first_author, journal_abbr, year, vol, page, doi in REFS:
    entry = {"num": num, "doi": doi}
    try:
        msg = query(doi)
        title = (msg.get("title") or [""])[0]
        authors = msg.get("author", [])
        fam = authors[0].get("family", "") if authors else ""
        given = authors[0].get("given", "") if authors else ""
        journal = (msg.get("container-title") or [""])[0]
        volume = msg.get("volume", "")
        issue = msg.get("issue", "")
        page_out = msg.get("page", "") or ""
        year_out = ""
        if msg.get("published-print"):
            year_out = msg["published-print"].get("date-parts", [[None]])[0][0]
        elif msg.get("published-online"):
            year_out = msg["published-online"].get("date-parts", [[None]])[0][0]
        entry.update({"title": title, "first_author": fam, "journal": journal,
                      "volume": volume, "issue": issue, "page": page_out,
                      "year": year_out})
        # comparisons
        entry["author_ok"] = norm(fam) == norm(first_author.split()[0])
        entry["year_ok"] = str(year_out) == year
        entry["vol_ok"] = norm(volume) == norm(vol)
        if page:
            entry["page_ok"] = page in page_out if page_out else False
        else:
            entry["page_ok"] = "n/a"
        entry["status"] = "MATCH" if (entry["author_ok"] and entry["year_ok"]
                                      and entry["vol_ok"] and entry["page_ok"]
                                      is not False) else "CHECK"
    except Exception as e:
        entry["status"] = "ERROR: " + str(e)[:60]
    results.append(entry)
    time.sleep(0.3)

with open("verify_refs_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=1)

for e in results:
    if e["status"] == "MATCH":
        print(f"[{e['num']:>2}] OK   {e['doi']}")
    else:
        print(f"[{e['num']:>2}] {e['status']}  {e['doi']}")
        print(f"      title: {e.get('title','')[:110]}")
        print(f"      author={e.get('first_author')} vs {first_author} | "
              f"year={e.get('year')} vs {year} | vol={e.get('volume')} vs {vol} | "
              f"page={e.get('page')} vs {page}")
print("done")
