"""Resolves the 11 manuscript references programmatically (read-only GET requests).
Usage: python code/resolve_refs.py  -> writes validation/reference_resolution_log.json
DOIs: Crossref REST works/{doi} (title/year compared to manuscript). DataCite fallback for 10.13003.
PMIDs: NCBI esummary (title, year). Web items: HTTP status of the cited URL.
Not part of verify_numbers.py; needs network."""
import json, re, sys, urllib.request, urllib.parse, datetime
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
UA = {"User-Agent": "reference-resolution-check/1.0"}
def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e: return e.code, ""
    except Exception as e: return 0, str(e)
ms = (ROOT / "manuscript.md").read_text(encoding="utf-8")
refs = ms.split("## References")[1].split("## Appendix")[0]
items = re.findall(r"^(\d+)\. (.*)$", refs, re.M)
log = {"run_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "refs": []}
for num, text in items:
    e = {"n": int(num)}
    doi = re.search(r"https://doi\.org/(\S+?)(?:\s|$)", text)
    pmid = re.search(r"PMID: (\d+)", text)
    yr = re.search(r"\b(19|20)\d\d\b", text.split("https")[0] if "https" in text else text)
    if doi:
        d = doi.group(1).rstrip("."); e["doi"] = d
        s, body = get("https://api.crossref.org/works/" + urllib.parse.quote(d))
        e["crossref_status"] = s
        if s == 200:
            m = json.loads(body)["message"]; e["registered_title"] = (m.get("title") or [""])[0]
            e["registered_year"] = ((m.get("issued") or {}).get("date-parts") or [[None]])[0][0]
        else:
            s2, b2 = get("https://api.datacite.org/dois/" + urllib.parse.quote(d)); e["datacite_status"] = s2
            if s2 == 200:
                a = json.loads(b2)["data"]["attributes"]; e["registered_title"] = (a.get("titles") or [{}])[0].get("title"); e["registered_year"] = a.get("publicationYear")
        e["doi_resolved"] = e.get("registered_title") is not None
    if pmid:
        s, body = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + pmid.group(1))
        e["pmid"] = pmid.group(1); e["pubmed_status"] = s
        if s == 200:
            r = json.loads(body)["result"].get(pmid.group(1), {}); e["pubmed_title"] = r.get("title"); e["pubmed_pubdate"] = r.get("pubdate"); e["pubmed_doi"] = next((i["value"] for i in r.get("articleids", []) if i["idtype"] == "doi"), None)
    if not doi:
        u = re.search(r"(https?://\S+)", text); 
        if u:
            url = u.group(1).rstrip(".,;)"); s, _ = get(url); e["url"] = url; e["url_http_status"] = s
    e["manuscript_text"] = text[:110]
    log["refs"].append(e)
(ROOT / "validation" / "reference_resolution_log.json").write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
for e in log["refs"]: print(e["n"], e.get("doi_resolved"), e.get("crossref_status"), e.get("pubmed_status"), e.get("url_http_status"), (e.get("registered_title") or e.get("pubmed_title") or "")[:70].encode("ascii","replace").decode())
