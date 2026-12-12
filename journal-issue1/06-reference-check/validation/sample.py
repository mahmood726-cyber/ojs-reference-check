"""Draw samples A, B and C described in PROTOCOL.md. Public data only.

NCBI and Crossref are called with a generic client name and no contact details.
"""
import collections
import csv
import json
import pathlib
import random
import time
import urllib.parse
import urllib.request

OUT = pathlib.Path(__file__).resolve().parent
SEED = 20261208
UA = {"User-Agent": "reference-check-validation/1.0"}
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"


def get(url, data=None):
    for attempt in range(6):
        try:
            req = urllib.request.Request(url, data=data, headers=UA)
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read().decode("utf-8"), strict=False)
        except Exception as e:  # retried, then raised
            last = e
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"failed: {url}: {last}")


def esearch(term, **kw):
    q = dict(db="pubmed", term=term, retmode="json", retmax=10000, **kw)
    time.sleep(0.4)
    return get(EUTILS + "esearch.fcgi?" + urllib.parse.urlencode(q))["esearchresult"]


def esummary(pmids):
    body = urllib.parse.urlencode(dict(db="pubmed", id=",".join(map(str, pmids)), retmode="json")).encode()
    time.sleep(0.4)
    return get(EUTILS + "esummary.fcgi", body)["result"]


def doi_of(rec):
    for a in rec.get("articleids", []):
        if a.get("idtype") == "doi" and a.get("value", "").startswith("10."):
            return a["value"].strip()
    return None


def year_of(rec):
    return rec.get("pubdate", "")[:4]


def frame():
    term = '"Retracted Publication"[pt]'
    total = int(esearch(term)["count"])
    ids = set()
    spans = [(1800, 1979)] + [(y, y) for y in range(1980, 2028)]
    for lo, hi in spans:
        r = esearch(term, datetype="pdat", mindate=f"{lo}", maxdate=f"{hi}")
        if int(r["count"]) > len(r["idlist"]):
            raise RuntimeError(f"span {lo}-{hi} truncated: {r['count']}")
        ids.update(int(x) for x in r["idlist"])
    return total, sorted(ids)


def sample_a(ids):
    order = ids[:]
    random.Random(SEED).shuffle(order)
    rows, no_doi, i = [], 0, 0
    while len(rows) < 400:
        batch = order[i:i + 200]
        i += 200
        res = esummary(batch)
        for p in batch:
            rec = res.get(str(p), {})
            if len(rows) == 400:
                break
            if "Retracted Publication" not in rec.get("pubtype", []):
                continue
            d = doi_of(rec)
            if not d:
                no_doi += 1
                continue
            rows.append(dict(pmid=p, doi=d, year=year_of(rec), title=rec.get("title", "")))
    return rows, no_doi


def sample_b(a_rows, max_pmid):
    quota = collections.Counter(r["year"] for r in a_rows)
    rng = random.Random(SEED + 1)
    rows, seen, drawn = [], set(), 0
    while sum(quota.values()) > 0:
        batch = []
        while len(batch) < 200:
            p = rng.randint(1, max_pmid)
            if p not in seen:
                seen.add(p)
                batch.append(p)
        drawn += 200
        res = esummary(batch)
        for p in batch:
            rec = res.get(str(p), {})
            types = rec.get("pubtype", [])
            y = year_of(rec)
            d = doi_of(rec)
            if (quota.get(y, 0) > 0 and d and "Journal Article" in types
                    and "Retracted Publication" not in types
                    and "Retraction of Publication" not in types):
                quota[y] -= 1
                rows.append(dict(pmid=p, doi=d, year=y, title=rec.get("title", "")))
        if drawn > 200000:
            break
    return rows, drawn, {k: v for k, v in quota.items() if v}


def sample_c():
    rows, seen_works, seen = [], set(), set()
    url = "https://api.crossref.org/works?filter=has-references:true&sample=100&select=DOI,reference"
    calls = 0
    while len(rows) < 1200 and calls < 120:
        calls += 1
        time.sleep(1.2)
        for w in get(url)["message"]["items"]:
            if w["DOI"] in seen_works:
                continue
            seen_works.add(w["DOI"])
            n = 0
            for ref in w.get("reference", []):
                s, d = ref.get("unstructured"), ref.get("DOI")
                if s and d and d.lower() in s.lower() and (s, d) not in seen and n < 5 and len(rows) < 1200:
                    seen.add((s, d))
                    rows.append(dict(citing_doi=w["DOI"], deposited_doi=d, reference=s))
                    n += 1
    return rows, calls, len(seen_works)


def write(name, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    total, ids = frame()
    a, no_doi = sample_a(ids)
    write("sample_a_retracted.csv", a)
    print("A", len(a), "frame", total, len(ids), "no doi passed over", no_doi, flush=True)
    b, drawn, unfilled = sample_b(a, max(ids))
    write("sample_b_other.csv", b)
    print("B", len(b), "random PMIDs drawn", drawn, "unfilled", unfilled, flush=True)
    c, calls, works = sample_c()
    write("sample_c_strings.csv", c)
    print("C", len(c), "calls", calls, "works", works, flush=True)
    (OUT / "sampling_log.json").write_text(json.dumps(dict(
        seed=SEED, drawn_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        frame_count_reported=total, frame_ids_collected=len(ids),
        a_n=len(a), a_passed_over_no_doi=no_doi, b_n=len(b), b_random_pmids_drawn=drawn,
        b_unfilled=unfilled, c_n=len(c), c_calls=calls, c_citing_works_seen=works), indent=1), encoding="utf-8")
