# Validation re-run: rules fixed before any result was seen (8 December 2026)

Reason: the scripts and sample lists behind the README figures were not found, so
those figures cannot be re-run. This is a new measurement with new samples.

Code under test: release v1.0.0.0 (commit 599393e), classes `DoiExtractor`,
`DoiLookup`, `ReferenceChecker`, run from the PHP command line with a plain curl
fetcher (not inside OJS).

## Sample A: papers PubMed lists as retracted
- Frame: all PMIDs matching `"Retracted Publication"[pt]`, collected year by year.
- Random order with seed 20261208; take the first 400 records that have a DOI in
  PubMed. Record how many were passed over for lacking one.
- Each DOI is given to the checker as `https://doi.org/<DOI>`.
- Outcome: the status returned. Primary: proportion `retracted`.
  Secondary: proportion `no_notice`; where the retraction signal came from.

## Sample B: other PubMed articles
- Random PMIDs (same seed) between 1 and the highest PMID in the frame.
- Keep records of type Journal Article that have a DOI and are not typed
  Retracted Publication or Retraction of Publication, filling the same number
  per publication year as sample A (400 in total).
- Outcome: proportion shown as `retracted`. Any such record is inspected and reported.

## Sample C: DOI extraction from reference strings
- Crossref `sample=` draws of works with deposited references.
- Keep unstructured reference strings that literally contain their deposited DOI
  (case ignored), at most 5 per citing work, until 1,200 strings.
- Outcome: proportion for which the deposited DOI is among the extracted DOIs;
  every miss is listed.

## Timing
- One list of 500 different DOIs (from samples A, B and C), with the 45-second
  time budget the plugin uses. Outcome: seconds taken and number `check_failed`.

No change to the plugin is made in response to any result. 95% intervals are
Wilson intervals.
