"""Checks the numbers in manuscript.md against validation/ (saved lists and per-record results).
Usage: python code/verify_numbers.py   Exit 1 on any failure. Does not repeat the live lookups.
Not covered: software-test counts (3.1), continuous-integration jobs, figure images, references."""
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
print(f"{n} checks, {n-len(bad)} passed, {len(bad)} failed")
for x in bad: print("FAIL", x)
print("statuses A", dict(A), "B", dict(B))
sys.exit(1 if bad else 0)
