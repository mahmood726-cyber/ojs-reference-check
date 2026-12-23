"""Post hoc checks added 23 Dec 2026 (read-only GET requests; needs network).
Writes validation/post_hoc_checks.json. Not part of the pre-specified protocol.
 1. HTTP status and access date for web items (refs 9, 10, GetFTR plugin-gallery URL).
 2. PubMed lookup of ref 3 by DOI and by title (no guessing).
 3. Share of deposited references that carry a DOI, in a Crossref random sample of works with references.
 4. Partial check of the 400 comparison records against OpenAlex 'is_retracted'."""
import csv, json, time, datetime, urllib.request, urllib.parse
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; V = ROOT / "validation"
UA = {"User-Agent": "reference-check-posthoc/1.0"}
def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (403, 404): return e.code, ""
            last = e.code
        except Exception as e: last = str(e)
        time.sleep(2 * (i + 1))
    return 0, str(last)
now = datetime.datetime.now(datetime.timezone.utc)
out = {"run_utc": now.isoformat(timespec="seconds")}
out["web"] = []
for name, u in (("ref 9", "https://inera.com/?p=3664"), ("ref 10", "https://cran.r-project.org/package=retraction"),
                ("GetFTR plugin-gallery", "https://github.com/pkp/plugin-gallery/blob/main/plugins.xml")):
    s, body = get(u); out["web"].append({"item": name, "url": u, "http_status": s, "accessed": now.date().isoformat(), "bytes": len(body)})
s, body = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&term=" + urllib.parse.quote('"10.1007/s11192-020-03631-1"[AID]'))
r1 = json.loads(body)["esearchresult"]["idlist"] if s == 200 else None
s, body = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&term=" + urllib.parse.quote('"Continued post-retraction citation of a fraudulent clinical trial report"[Title]'))
r2 = json.loads(body)["esearchresult"]["idlist"] if s == 200 else None
out["ref3_pubmed"] = {"by_doi": r1, "by_title": r2}
# 3. DOI share in deposited references
works = refs = with_doi = with_unstr = 0; seen = set()
for _ in range(10):
    time.sleep(1.2)
    s, body = get("https://api.crossref.org/works?filter=has-references:true&sample=100&select=DOI,reference")
    if s != 200: continue
    for w in json.loads(body)["message"]["items"]:
        if w["DOI"] in seen: continue
        seen.add(w["DOI"]); works += 1
        for ref in w.get("reference", []):
            refs += 1; with_doi += bool(ref.get("DOI")); with_unstr += bool(ref.get("unstructured"))
out["doi_share"] = {"works": works, "references": refs, "with_deposited_doi": with_doi, "with_unstructured_text": with_unstr,
                    "share_pct": round(100 * with_doi / refs, 1) if refs else None}
# 4. OpenAlex check of comparison sample
rows = list(csv.DictReader(open(V / "sample_b_other.csv", encoding="utf-8")))
dois = [r["doi"].lower() for r in rows]; found = {}; 
for i in range(0, len(dois), 50):
    chunk = dois[i:i + 50]; time.sleep(0.5)
    s, body = get("https://api.openalex.org/works?per-page=50&select=doi,is_retracted&filter=doi:" + "|".join("https://doi.org/" + urllib.parse.quote(d, safe="/()") for d in chunk))
    if s == 200:
        for w in json.loads(body)["results"]: found[(w["doi"] or "").replace("https://doi.org/", "").lower()] = w["is_retracted"]
out["openalex_comparison"] = {"records": len(dois), "found": len(found), "is_retracted_true": sum(1 for v in found.values() if v), "retracted_dois": [d for d, v in found.items() if v]}
(V / "post_hoc_checks.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
