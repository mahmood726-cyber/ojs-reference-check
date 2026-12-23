"""Novelty literature search (PubMed, read-only). Writes validation/literature_search.json. Needs network."""
import json, urllib.request, urllib.parse, datetime
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
Q = {
 "Q1": '(retracted OR retraction) AND ("reference list" OR citations OR bibliography OR references) AND (automated OR tool OR software OR plugin OR screening) AND (manuscript OR submission OR bibliography)',
 "Q2": '"Open Journal Systems" AND (retraction OR retracted)',
 "Q3": '(retracted OR retraction) AND (reference checking OR "reference lists") AND (editorial OR editors OR journal) AND (Crossref OR "Retraction Watch")',
}
def get(u): return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "lit-search/1.0"}), timeout=30).read())
out = {"searched_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "database": "PubMed (NCBI E-utilities), no date or language limits", "queries": {}}
for k, q in Q.items():
    ids = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=100&term=" + urllib.parse.quote(q))["esearchresult"]["idlist"]
    recs = []
    if ids:
        r = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + ",".join(ids))["result"]
        recs = [{"pmid": i, "year": r[i].get("pubdate", "")[:4], "title": r[i].get("title")} for i in ids]
    out["queries"][k] = {"query": q, "n": len(ids), "records": recs}
(ROOT / "validation" / "literature_search.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
for k, v in out["queries"].items():
    print(k, v["n"])
    for x in v["records"]: print(" ", x["pmid"], x["year"], x["title"][:140].encode("ascii", "replace").decode())
