"""Checks the numbers in manuscript.md against validation/ (saved lists and per-record results).
Usage: python code/verify_numbers.py   Exit 1 on any failure. Does not repeat the live lookups.
Not covered: software-test counts (3.1), continuous-integration jobs, figure images. References are checked by code/resolve_refs.py (network)."""
import csv, json, math, re, statistics as st, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; V = ROOT / "validation"
ms = (ROOT / "manuscript.md").read_text(encoding="utf-8")
J = lambda n: json.loads((V / n).read_text(encoding="utf-8"))
a, b, c, t, log = J("result_a.json"), J("result_b.json"), J("result_c.json"), J("result_timing.json"), J("sampling_log.json")
n = 0; bad = []
def chk(d, ok):
    global n; n += 1
    if not ok: bad.append(d)
def has(x): chk(f"text '{x}'", x in ms)
def wilson(k, m, z=1.959964):
    p = k / m; d = 1 + z * z / m; mid = (p + z * z / (2 * m)) / d
    h = z * math.sqrt(p * (1 - p) / m + z * z / (4 * m * m)) / d
    return 100 * max(0, mid - h), 100 * (mid + h)
A = Counter(r["status"] for r in a["rows"]); B = Counter(r["status"] for r in b["rows"])
chk("400 and 400 records", len(a["rows"]) == len(b["rows"]) == 400)
RET = sum(A[k] for k in ("retracted", "withdrawn", "removed")); BRET = sum(B[k] for k in ("retracted", "withdrawn", "removed"))
lo, hi = wilson(RET, 400)
has(f"{RET} ({RET/4:.1f}%; 95% confidence interval {lo:.1f} to {hi:.1f})"); has(f"{A['no_notice']} ({A['no_notice']/4:.1f}%)")
has(f"(upper 95% limit {wilson(BRET, 400)[1]:.1f}%)"); chk("none of comparison shown retracted", BRET == 0)
def cell(x): return f"{x} ({x/4:.1f}%)"
def row(name, pat):
    m = re.search(r"^\| " + re.escape(name) + r" \| (.*?) \| (.*?) \|$", ms, re.M)
    chk(f"Table 2 row {name}", bool(m) and (m.group(1), m.group(2)) == pat)
row("Retracted, withdrawn or removed", (cell(RET), str(BRET)))
row("Correction published", (str(A["corrected"] + A["correction"]), str(B["corrected"] + B["correction"])))
row("Other update notice", (str(A["notice"]), str(B["notice"])))
row("DOI exists outside Crossref", (str(sum(v for k, v in A.items() if "crossref" in k or k in ("other_agency", "elsewhere"))), str(sum(v for k, v in B.items() if "crossref" in k or k in ("other_agency", "elsewhere")))))
row("No notice found", (cell(A["no_notice"]), str(B["no_notice"])))
chk("Table 2 rows add to 400", len(a["rows"]) == 400)
k = c["n"] - len(c["misses"]); lo, hi = wilson(k, c["n"])
has(f"{k:,} of {c['n']:,}"); has(f"{100*k/c['n']:.1f}%; 95% CI {lo:.1f} to {hi:.1f}")
fails = [r["summary"].get("check_failed", 0) for r in t["runs"]]
chk("three timing runs over the limit", len(t["runs"]) == 3 and all(r["seconds"] > 45 and r["references"] == 500 for r in t["runs"]))
has(f"{min(fails)} to {max(fails)} references")
has(f"all {log['frame_count_reported']:,} PubMed records"); has(f"{log['a_passed_over_no_doi']} without a DOI")
has(f"{log['a_n'] + log['a_passed_over_no_doi']} records were examined"); has(f"{log['b_random_pmids_drawn']:,} random identifiers")
ya = [int(r["year"][:4]) for r in csv.DictReader(open(V / "sample_a_retracted.csv", encoding="utf-8"))]
has(f"from {min(ya)} to {max(ya)} (median {st.median(ya):.0f})")
yb = [int(r["year"][:4]) for r in csv.DictReader(open(V / "sample_b_other.csv", encoding="utf-8"))]
chk("samples matched on publication year", Counter(ya) == Counter(yb))

# --- added 22 Dec 2026: post hoc sensitivity, PPV illustration, literature search, scope statement ---
NOTICE = re.compile(r"^(retraction for|article withdrawal|withdrawal|editorial expression of concern|expression of concern|erratum)", re.I)
miss_n = [r for r in a["rows"] if r["status"] == "no_notice" and NOTICE.search(r["title"])]
chk("six missed records are notices by title", len(miss_n) == 6)
den = 400 - len(miss_n); lo2, hi2 = wilson(RET, den)
has(f"{RET} of {den} records were shown as retracted ({100*RET/den:.1f}%; 95% CI {lo2:.1f} to {hi2:.1f})")
has(f"(post hoc: {RET} of the {den} records that were not notices, {100*RET/den:.1f}%)")
det_n = [r for r in a["rows"] if r["status"] == "retracted" and re.match(r"^(retraction:|withdrawal:)", r["title"], re.I)]
chk("two detected records are notices by title", len(det_n) == 2)
has(f"{RET-len(det_n)} of {den-len(det_n)} ({100*(RET-len(det_n))/(den-len(det_n)):.1f}%)")
ppv = lambda s_, f, p: 100 * s_ * p / (s_ * p + f * (1 - p))
has(f"about {ppv(RET/400, 0.010, 0.001):.0f} in 100 flagged"); has(f"it would be about {ppv(RET/400, 0.001, 0.001):.0f} in 100")
ls = J("literature_search.json")
q = [x["n"] for x in ls["queries"].values()]
has(f"They returned {q[0]}, {q[1]} and {q[2]} records")
pm = {x["pmid"] for v_ in ls["queries"].values() for x in v_["records"]}
for pid in ("31666272", "31194762", "38512253"):
    chk(f"PMID {pid} in literature search and manuscript", pid in pm and f"PMID: {pid}" in ms)
chk("scope statement for section 3.1 present", "not covered by the number-checking script" in ms)
rl = J("reference_resolution_log.json")
chk("all DOI references resolved", all(e.get("doi_resolved") for e in rl["refs"] if "doi" in e) and sum("doi" in e for e in rl["refs"]) == 12)

# --- added 23 Dec 2026: source split, extraction-failure split, notice-title lists, post hoc checks, abstract split ---
SRC = Counter()
for r in a["rows"]:
    if r["status"] == "retracted":
        SRC[tuple(sorted({n["source"] for d in r["dois"] for n in d["notices"] if n["type"] in ("retraction", "withdrawal", "removal", "title marked as retracted or withdrawn")}))] += 1
has(f"in {SRC[('publisher', 'retraction-watch')]}, from Retraction Watch only in {SRC[('retraction-watch',)]}, from the publisher only in {SRC[('publisher',)]}, and from the title rule alone in {SRC[('Crossref title',)]}")
chk("source split sums to detected", sum(SRC.values()) == RET and (SRC[("publisher", "retraction-watch")], SRC[("retraction-watch",)], SRC[("publisher",)], SRC[("Crossref title",)]) == (225, 88, 62, 5))
fs = Counter()
for m in c["misses"]:
    e, d = m["extracted"], m["deposited_doi"]
    if not e: fs["no_doi_read"] += 1
    elif e[0] == d + "/": fs["slash"] += 1
    elif e[0].startswith(d) and e[0] != d: fs["text_after"] += 1
    else: fs["other"] += 1
chk("extraction failures 15 / 2 / 1 and none unclassified", (fs["text_after"], fs["no_doi_read"], fs["slash"], fs["other"]) == (15, 2, 1, 0) and len(c["misses"]) == 18)
has(f"In {fs['text_after']} of the {len(c['misses'])} failures"); has(f"In two, an ISSN"); has("In one, a trailing slash")
MISS6 = {"26912955", "28481061", "34873730", "17177760", "38907615", "34125180"}; DET2 = {"25495559", "37151180"}
chk("six missed notices by explicit PMID list", {r["pmid"] for r in miss_n} == MISS6 and all(r["status"] == "no_notice" for r in a["rows"] if r["pmid"] in MISS6))
chk("two detected notices by explicit PMID list", {r["pmid"] for r in det_n} == DET2)
has("20 were not detected: 16 (4.0%) had no notice, 3 had a correction notice only and 1 had a DOI registered outside Crossref")
chk("20 not detected = 16 + 3 + 1", 400 - RET == 20 and (A["no_notice"], A["corrected"], A["not_in_crossref"]) == (16, 3, 1))
ph = J("post_hoc_checks.json")
def ent(rows, types):
    ents = [n for r in rows for d in r["dois"] for n in d["notices"] if n["type"] in types]
    return len(ents), len({n["doi"] for n in ents}), len({r["pmid"] for r in rows if any(n["type"] in types for d in r["dois"] for n in d["notices"])})
eoc = ent(a["rows"], {"expression_of_concern"}); cor = ent(a["rows"], {"erratum", "correction"})
has(f"{eoc[0]} expression-of-concern entries ({eoc[1]} distinct notices, attached to {eoc[2]} papers)")
has(f"{cor[0]} correction-type entries ({sum(1 for r in a['rows'] for d in r['dois'] for n in d['notices'] if n['type']=='erratum')} errata and {sum(1 for r in a['rows'] for d in r['dois'] for n in d['notices'] if n['type']=='correction')} corrections; {cor[1]} distinct notices, attached to {cor[2]} papers)")
ds = ph["doi_share"]; has(f"{ds['with_deposited_doi']:,} of {ds['references']:,} references ({ds['share_pct']}%)")
oa = ph["openalex_comparison"]; has(f"OpenAlex marked {oa['is_retracted_true']} of the {oa['records']} comparison records as retracted ({oa['found']} of {oa['records']} found)")
chk("comparison non-clean records: 1 erratum, 1 new version, 1 outside Crossref", Counter(r["status"] for r in b["rows"] if r["status"] != "no_notice") == {"corrected": 1, "notice": 1, "not_in_crossref": 1})
chk("web references HTTP 200 and dated", all(w["http_status"] == 200 and w["accessed"] == "2026-12-23" for w in ph["web"]) and len(ph["web"]) == 3)
chk("ref 3 has no PubMed record and no PMID in text", ph["ref3_pubmed"] == {"by_doi": [], "by_title": []} and "s11192-020-03631-1 (not indexed in PubMed" in ms)
chk("15 references numbered", re.search(r"^15\. Public Knowledge Project", ms, re.M) is not None and "[15]" in ms)
chk("ref 1 year note and citation contexts", "PubMed lists February 2022" in ms and "post-retraction citation contexts" in ms)
chk("limitations all carry a class", len(re.findall(r"^- \[Class [FHX]\]", ms, re.M)) == 14)
print(f"{n} checks, {n-len(bad)} passed, {len(bad)} failed")
for x in bad: print("FAIL", x)
print("statuses A", dict(A), "B", dict(B))
sys.exit(1 if bad else 0)
