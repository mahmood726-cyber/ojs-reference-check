# DEVIATIONS: paper 06, Reference Check

Real deviations from the written protocol (`validation/PROTOCOL.md`, not edited) and from the plan:

1. Trailing-slash fault in released code 1.0.0.0 was left uncorrected during the evaluation, as the protocol fixed the code under test. Corrected later in the repository (commit d7b637f); no release contains it; corrected code not evaluated.
2. Post hoc inspection of the titles of the 16 missed records (done after results). Six are themselves notices.
3. Post hoc sensitivity analysis excluding those six notices (380/394, 96.4%), and a variant also excluding two detected notices (378/392). Not in the protocol; labelled post hoc in the manuscript.
4. Post hoc positive-predictive-value illustration with assumed prevalence and false-flag rates. Not measured.
5. Literature search for novelty (PubMed, 22 Dec 2026) was not part of the protocol; added after review.
6. The timing test did not reach the 500-DOI limit within 45 s (47.3, 48.4, 45.8 s); reported as a negative result.
7. Earlier samples (93.7%, 98.0% headlines in the project README and shortlist) could not be re-run and are not used.
8. The protocol has no hash or git timestamp; its date rests on file times.
9. Post hoc checks on 23 December 2026 (code/post_hoc_checks.py, validation/post_hoc_checks.json): DOI share in a Crossref sample, OpenAlex flag for the comparison sample, HTTP status of web references, PubMed search for reference 3. Not in the protocol; labelled post hoc in the manuscript. The Crossref sample is unseeded.
10. The 23 December review described the 16 undetected records as the only misses among Crossref-returned records; recomputation shows 20 not detected (16 no notice, 3 correction only, 1 outside Crossref). The review also quoted 92 correction notices; recomputation gives 95 entries. The manuscript uses the recomputed values.
