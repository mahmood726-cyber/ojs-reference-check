# Reference Check: an Open Journal Systems plugin that shows editors retraction and update notices for cited works before publication

**Article type:** Software article

**Author:** Mahmood Ahmad

**Affiliation:** Royal Free Hospital, London, United Kingdom [OWNER TO CONFIRM: exact affiliation wording; other drafts by this author also list Tahir Heart Institute, Rabwah, Pakistan]

**ORCID:** [OWNER TO CONFIRM: 0000-0001-9107-3704 or 0009-0003-7781-4478]

**Correspondence:** [OWNER TO CONFIRM: corresponding e-mail address]

## Abstract

**Background:** Research papers that have been withdrawn as unreliable (retracted) continue to be cited. Crossref, which registers identifiers for scholarly works, publishes retraction and correction notices. We describe a free plugin for the journal software Open Journal Systems (OJS) that looks up these notices for the works cited in a submitted article.

**Implementation:** Reference Check is a GPL-3.0 plugin for OJS 3.5.0-4 and later. On request it reads the DOIs written in the references, asks Crossref for update notices and asks doi.org about DOIs that Crossref does not return. Each reference receives one of ten statuses. A failed lookup is never reported as a clean result. The plugin gives warnings only and stores nothing.

**Evaluation:** We ran the released code (version 1.0.0.0) outside OJS on random samples on 8 December 2026. Of 400 papers that PubMed lists as retracted and that have a Digital Object Identifier (DOI), 380 (95.0%; 95% confidence interval 92.4 to 96.7) were shown as retracted and 20 were not detected: 16 (4.0%) had no notice, 3 had a correction notice only and 1 had a DOI registered outside Crossref. At least six of the 16 with no notice were themselves notices (post hoc: 380 of the 394 records that were not notices, 96.4%). None of 400 other PubMed articles, matched by publication year, was shown as retracted (upper 95% limit 1.0%). The DOI was read exactly in 1,182 of 1,200 reference strings that contained it (98.5%). The design maximum of 500 DOIs per check did not complete within the 45-second budget on the test network in any of three runs, leaving 27 to 146 references unchecked.

**Conclusions:** The plugin flagged 95% of a sample of retracted papers that had a DOI; 20 of 400 were not detected. The 500-DOI design maximum could not be completed within the 45-second budget. It does not check references without a DOI, "no notice found" does not show that a work is sound, and its effect on editorial decisions has not been studied.

**Keywords (MeSH):** Retraction of Publication as Topic; Periodicals as Topic; Editorial Policies; Scientific Misconduct; Software; Publishing

**Other keywords:** Open Journal Systems; Crossref; Retraction Watch; reference checking

**Abbreviations:** API, application programming interface; CI, confidence interval; DOI, Digital Object Identifier; HTTPS, secure Hypertext Transfer Protocol; IP, Internet Protocol; ISSN, International Standard Serial Number; OJS, Open Journal Systems; PHP, PHP: Hypertext Preprocessor; PKP, Public Knowledge Project; STARD, Standards for Reporting Diagnostic Accuracy Studies

## 1. Background

Retraction does not end citation. In an analysis of biomedical citation contexts, only 722 of 13,252 post-retraction citation contexts (5.4%) acknowledged the retraction [1]. A study of articles retracted in 2014 found that most later citations to the often-cited ones were positive [2], and a single falsified trial report was still being cited uncritically eleven years after its retraction [3].

Crossref metadata can record corrections, retractions and other updates [4]. In 2023 Crossref acquired the Retraction Watch database and made it openly available alongside the notices that publishers register themselves [5]. Databases differ in which retracted works they record [6], so any single source will miss some. A study of 441 retracted public health papers found that fewer than half of 2,841 database records indicated the retraction [7].

Open Journal Systems is open-source software for managing and publishing scholarly journals [8]. On 8 December 2026 the PKP Plugin Gallery listed a GetFTR integration whose description says that it flags retracted or updated content [15]; it adds buttons for access to full text and requires an integrator identifier. To place the plugin in the literature, PubMed was searched on 22 December 2026 with no date or language limits. Three queries combined retraction terms with reference-list, citation and bibliography terms, software terms (automated, tool, software, plugin, screening) and journal terms; one of them was "Open Journal Systems" AND (retraction OR retracted). They returned 83, 0 and 5 records; titles were screened by one reviewer (an AI system), and the queries, counts and PMIDs are in Supplementary File 1. The relevant records measured or described citations of retracted papers [12-14] (others in the set were off-topic or bibliometric counts of retractions); none described a journal-system plugin or a tool that screens submitted reference lists. PubMed does not index most software, so the tools below were found by web search on 12 December 2026 and are not a systematic sample. Checking reference lists for retractions is not new: the reference-editing service Edifix matches references against the Retraction Watch database [9], and the R package "retraction" scans manuscripts and bibliographies [10]. Reference Check provides this inside OJS: a report for editors, before publication, on the works a submission cites.

## 2. Implementation

### 2.1 What the editor sees

The editor opens a submission, goes to the publication's reference list and selects "Check references". The panel counts the results and lists the references that need attention, with a link to each notice (Figure 2). The endpoint is restricted to site administrators, journal managers, section editors and assistants who already have access to the submission. Authors, reviewers and readers cannot run it.

### 2.2 How a reference is classified

Figure 1 shows the steps and Table 1 lists the statuses. DOIs are read from the free text of each reference, including DOIs inside links. Trailing punctuation, labels and query strings are removed. Crossref is queried in batches of 40 for update notices and titles. For DOIs that Crossref does not return, the doi.org registration-agency service says whether the DOI is registered elsewhere or does not exist.

![**Figure 1.** How Reference Check assigns a status to each reference. Text read as a Digital Object Identifier (DOI) is looked up in the Crossref REST application programming interface and, if not returned, at doi.org. Any lookup that fails is reported as not checked.](figures/figure1_pipeline.png "Flow diagram. A saved reference list goes to DOI reading, then to Crossref. Records returned by Crossref are classed by their update notices or title. DOIs not returned are asked about at doi.org. References without a readable DOI are reported without any request. Failed lookups are reported as could not be checked. Each reference ends with one status.")

**Table 1. The ten statuses Reference Check can give a reference, from most to least urgent. A reference with several Digital Object Identifiers (DOIs) takes the most urgent.**

| Status shown | Meaning |
|---|---|
| Retracted, withdrawn or removed | Crossref holds such a notice, or the Crossref title is marked as retracted or withdrawn |
| Expression of concern | Crossref holds an expression of concern |
| Correction published | Correction, corrigendum, erratum, addendum or clarification |
| Other update notice | Any other notice, such as a new version |
| DOI not found | The DOI does not exist |
| A DOI could not be read | It is broken off, or the string is unfit to send |
| Could not be checked | A lookup failed or ran out of time |
| DOI exists outside Crossref | Retraction status was not checked |
| No notice found | Crossref held no update notice at the time of the check |
| No DOI | Not checked |

![**Figure 2.** The Reference Check panel in an Open Journal Systems test installation after checking four example references: one retracted paper, one mistyped Digital Object Identifier (DOI), one with no notice and one without a DOI. Release 1.0.0.0 installed in a local OJS 3.5.0-6 with the PKP test journal; screenshot taken on 9 December 2026 at three times screen resolution.](figures/figure2_panel.png "Screenshot of the panel. It shows a Check references button, counts for each status, a red-bordered entry for a retracted 1998 Lancet paper with links to its correction and retraction notices, an entry for a DOI that was not found, and a caution that no notice found is not a verdict.")

### 2.3 Failure behaviour, privacy and limits

A request that errors, times out or returns an unexpected body produces "Could not be checked", not "No notice found". Only the strings read as DOIs are sent to Crossref and doi.org; strings containing an e-mail address are not sent. Other text written against a DOI without a space can be read as part of it and therefore be sent. The services also see the journal server's IP address. A check handles at most 500 DOIs within a 45-second budget for outside lookups. The plugin does not change a submission, block an editorial step, store results or add database tables.

## 3. Evaluation

### 3.1 Software tests

On 8 December 2026 the repository's 111 unit-test cases (153 assertions) and 8 interface-logic tests passed on a Windows computer with PHP 8.3.37, as did a five-case test against the live Crossref and doi.org services and a compatibility check against the code of OJS 3.5.0-6. The latter does not run a journal. The browser-test suite inside running OJS installations was not repeated for this article. Software-test counts and continuous-integration results are as reported in the project's records and are not covered by the number-checking script (Supplementary File 1), which checks only the figures that come from the saved sample files. The released package was also installed in a local OJS 3.5.0-6 with PKP's test journal (Figure 2). The project's continuous-integration record for the released commit (26 November 2026) shows all 13 jobs passing. These installed the package in OJS 3.5.0-4, 3.5.0-5 and 3.5.0-6 with PHP 8.2 to 8.4 and with MariaDB, MySQL or PostgreSQL (not every combination), using PKP's test journal. They covered access rules, hostile reference text, loss of the outside services, an automated accessibility scan, and the panel in Firefox and WebKit; one job confirmed that the unsupported release 3.5.0-3 is left unaffected.

### 3.2 Detection and extraction: methods

The rules below were written down on the day of the measurement, before the samples were drawn and run (Supplementary File 1; not registered). Reporting of the detection samples is guided by the Standards for Reporting Diagnostic Accuracy Studies (STARD 2015) [11] as far as they apply to a software lookup; the filled checklist is in the Appendix. The three plugin classes that extract, look up and report were run from the command line, not inside OJS.

- **Retracted papers.** From all 36,140 PubMed records typed "Retracted Publication", records were taken in random order until 400 had a DOI (11 without a DOI were passed over).
- **Other articles.** Random PubMed identifiers were drawn, keeping journal articles with a DOI that were not typed as retracted publications or retraction notices, until each publication year held as many as in the first sample (400 in total).
- **Reference strings.** From random Crossref works with deposited references, we kept reference strings that literally contain their deposited DOI, at most five per citing work (1,200 strings).
- **Speed.** One list of 500 different DOIs from the three samples was checked three times with the plugin's 45-second budget.

Intervals are 95% Wilson intervals. We took 400 records per PubMed group, without a formal sample size calculation; this gives a 95% confidence interval of about plus or minus 2 percentage points around 95%. Software: PHP 8.3.37 ran the plugin classes, Python 3.13.13 drew the samples, matplotlib 3.10.9 drew Figure 1 and Node.js 24.16.0 ran the interface-logic tests.

PubMed's publication type was used as the reference for retracted status because the National Library of Medicine assigns it separately from the plugin.

Flow: for the retracted sample, 411 records were examined, 11 lacked a DOI and 400 were checked; for the comparison sample, 2,400 random identifiers were drawn and 400 eligible records were checked. No checked record was excluded. Publication years of the retracted sample ran from 1984 to 2026 (median 2020).

An AI system (Claude, Anthropic; [OWNER TO CONFIRM: model version]) designed the validation, wrote and ran the sampling and checking scripts, and drew Figure 1, under the author's direction.

Post hoc checks, done on 23 December 2026 and not in the protocol (code/post_hoc_checks.py): (i) for references without a DOI, the share of deposited references that carry a DOI was counted in a random Crossref sample of works with deposited references (10 calls of up to 100 works); (ii) the 400 comparison records were looked up by DOI in OpenAlex and its retraction flag was read; (iii) the numbers of expression-of-concern and correction notices were counted in the per-record results for the retracted sample; (iv) the HTTP status of the web references was recorded.

### 3.3 Results

Table 2 gives the statuses returned for the two PubMed samples.

**Table 2. Status returned by Reference Check 1.0.0.0 for 400 papers that PubMed types as retracted and 400 other PubMed articles matched by publication year, 8 December 2026. All records had a DOI (Digital Object Identifier). Counts are records.**

| Status | PubMed retracted papers (n = 400) | Other PubMed articles (n = 400) |
|---|---|---|
| Retracted, withdrawn or removed | 380 (95.0%) | 0 |
| Correction published | 3 | 1 |
| Other update notice | 0 | 1 |
| DOI exists outside Crossref | 1 | 1 |
| No notice found | 16 (4.0%) | 397 |

Every record, including those with a DOI registered outside Crossref, is kept in the denominator and counted as not detected.

Among the 380 papers shown as retracted, the retraction signal was a structured notice from both the publisher and Retraction Watch in 225, from Retraction Watch only in 88, from the publisher only in 62, and from the title rule alone in 5.

We looked at the titles of the 16 missed records after the analysis. At least six are themselves notices (a retraction, a withdrawal, an expression of concern or an erratum) that PubMed also types as retracted publications. They were kept in the denominator. In a post hoc sensitivity analysis (not in the protocol) that removes the six missed notices, 380 of 394 records were shown as retracted (96.4%; 95% CI 94.1 to 97.9). This removes missed notices only; two detected records also appear from their titles to be notices ("Retraction:" and "Withdrawal:"), and removing them as well gives 378 of 392 (96.4%). Both rest on a title reading, not on a second reviewer.

The deposited DOI was read exactly in 1,182 of 1,200 strings (98.5%; 95% CI 97.6 to 99.0). In 15 of the 18 failures other text was written directly after the DOI (words, further numbers or the DOI repeated). In two, an ISSN was written directly before it, so no DOI was found. In one, a trailing slash was kept (the string ended "https://doi.org/10.2307/2967480/"); this is a fault in the released plugin, which strips trailing punctuation and page suffixes but not a bare slash, and so would probably send a DOI that Crossref does not know. It was not corrected during the evaluation, because the protocol fixed the code under test before the results were seen. It has since been corrected in the repository (commit d7b637f); no release includes the correction, and the corrected code was not evaluated. The effect on retraction detection was not measured.

None of the three 500-DOI runs finished within the budget. The runs took 47.3, 48.4 and 45.8 seconds and reported 27, 27 and 146 references as "Could not be checked".

Post hoc descriptive results. In the retracted sample the checker returned 14 expression-of-concern entries (10 distinct notices, attached to 10 papers) and 95 correction-type entries (72 errata and 23 corrections; 74 distinct notices, attached to 68 papers); an entry is one notice as reported by one source, so a notice reported by both the publisher and Retraction Watch counts twice. These are counts of notices returned, not measures of detection accuracy. In the comparison sample the checker returned one erratum, one new-version notice and one DOI registered outside Crossref; OpenAlex marked 0 of the 400 comparison records as retracted (400 of 400 found). OpenAlex draws partly on Retraction Watch and Crossref, so this is not an independent check. Among 1,000 random Crossref works with deposited references, 27,147 of 37,011 references (73.3%) carried a deposited DOI field; this describes Crossref-deposited reference lists, not submitted manuscripts.

## 4. Discussion

The plugin turns information that Crossref already publishes into a short list that an editor can act on. The detection figure therefore describes mainly how much of PubMed's retraction labelling is also recorded by Crossref and Retraction Watch, and only secondarily the software. Retraction Watch data matters to the result: for 88 of the 380 detections it was the only source of a structured retraction notice.

### Limitations

Each item is classed: F (fixed or measured in this version), H (needs a person or a live run), X (a limit of the design that cannot be removed).

- [Class H] Speed was measured only for 500-DOI lists, from one computer and network outside OJS; times for reference lists of ordinary length are unknown, and the 500-DOI maximum was not reached within the time budget.
- [Class F] The share of references that carry a DOI was measured post hoc in Crossref-deposited reference lists (73.3%, Section 3.3). Descriptive counts of expression-of-concern and correction notices are also given there.
- [Class X] References without a DOI are counted but not checked, and the share of such references in submitted manuscripts was not measured; the Crossref figure may not apply to them.
- [Class X] The detection sample consists of PubMed-indexed papers already known to be retracted, with a DOI. Performance for other fields, books, preprints or recent retractions may differ.
- [Class X] PubMed is not a complete or independent reference standard: it and Crossref receive information from overlapping sources, and PubMed's typing includes some notices (a post hoc sensitivity analysis is in Section 3.3).
- [Class F] For the "other articles", the three non-clean records are described and the retraction flag in OpenAlex was read for all 400 (0 flagged); this is a partial check, not independent of Retraction Watch.
- [Class X] The "other articles" were not individually verified as unretracted by a reference independent of the sources above. The result shows no false retraction flags relative to PubMed typing, not that none can occur. Only sensitivity was measured well. The positive predictive value depends on how common retracted papers are among the references checked and was not measured. As an illustration only, with sensitivity 95.0%, a false-flag rate at the upper 95% limit seen here (1.0%) and an assumed prevalence of 0.1% (an assumption, not a measurement), about 9 in 100 flagged references would be truly retracted; with an assumed false-flag rate of 0.1% it would be about 49 in 100. Editors should therefore read each flag and its notice, not treat a flag as a verdict.
- [Class H] A known fault remains in release 1.0.0.0: a trailing slash after a DOI is kept (Section 3.3), which probably yields "DOI not found" for such references. It affected one of 1,200 strings here; a correction is in the repository but not yet released.
- [Class H] The accuracy of detecting expressions of concern and corrections was not measured, because the reference standard does not label them; only counts of notices returned are given.
- [Class X] The extraction sample was drawn from the Crossref `sample` service, which cannot be seeded; a re-run would draw different strings. The PubMed samples used a fixed seed, but PubMed's "Retracted Publication" frame grows over time, so a later re-run would give different records and statuses.
- [Class X] Sample strings contain their DOI by construction, so the extraction figure does not describe references in which the DOI is damaged in other ways.
- [Class H] The author developed the software and ran the evaluation. It has not been tested by independent users, and no effect on editorial decisions or published content has been measured.
- [Class H] Installation from the live Plugin Gallery, Apache or nginx servers and screen readers have not been tested. Only English interface text is included.
- [Class H] The six title readings that classed missed records as notices, and the single-reviewer AI screening of the literature search, have not had a second human check.

## 5. Availability and requirements

- **Project name:** Reference Check for OJS
- **Source code:** https://github.com/mahmood726-cyber/ojs-reference-check
- **Version described:** 1.0.0.0 (commit 599393e), released 26 November 2026
- **Operating system and language:** any server that runs OJS; PHP and JavaScript
- **Requirements:** OJS 3.5.0-4 or later; HTTPS access to api.crossref.org and doi.org; no account with a third party
- **Licence:** GNU General Public License v3.0
- **Distribution:** release package on GitHub. A request to list it in the PKP Plugin Gallery (https://github.com/pkp/plugin-gallery/pull/597) was open and not yet reviewed on 8 December 2026.

## Declarations

**Author contributions (CRediT):** Mahmood Ahmad: [OWNER TO CONFIRM from: Conceptualization, Methodology, Software, Validation, Investigation, Data curation, Writing - original draft, Writing - review & editing, Supervision].

**Funding:** [OWNER TO CONFIRM: funding sources and grant numbers, or "This work received no specific funding"].

**Competing interests (draft):** The author developed and maintains the software described here. The author is also an editor of this journal, and the journal may be a user of the plugin. An editor independent of the author must handle this article, including the choice of reviewers and the decision; the author must have no part in those steps. [OWNER TO CONFIRM: wording, name of the handling editor, any other interests, and whether the journal uses the plugin.]

**Ethics approval and consent:** Ethics approval was not sought because the study used only public bibliographic metadata and software tests, with no human participants, patient data or animals. [OWNER TO CONFIRM.]

**Data availability:** The validation rules, sample lists and per-record results are in Supplementary File 1. They derive from public PubMed, Crossref and doi.org services, and statuses can change as notices are added. [OWNER TO CONFIRM: deposit the folder in a public repository and give its DOI here; the draft is not complete without a persistent identifier.]

**Code availability:** The plugin is at https://github.com/mahmood726-cyber/ojs-reference-check (version 1.0.0.0, commit 599393e, GPL-3.0). The sampling and validation scripts are in Supplementary File 1. [OWNER TO CONFIRM: archive the release and give its DOI.]

**Use of AI (draft):** An AI system (Claude, Anthropic; [OWNER TO CONFIRM: model version]) wrote the plugin's code, tests and documentation under the author's direction, designed and ran the validation, made Figure 1, drafted the manuscript and performed an internal review of it, which is not independent peer review. The project records that the author reviewed and approved the code. An AI system is not an author. [OWNER TO CONFIRM: that you have checked the data, analysis and text and take responsibility for them.]

## References

1. Hsiao TK, Schneider J. Continued use of retracted papers: temporal trends in citations and (lack of) awareness of retractions shown in citation contexts in biomedicine. Quantitative Science Studies. 2021;2(4):1144-1169 (year as registered at Crossref; PubMed lists February 2022). https://doi.org/10.1162/qss_a_00155 PMID: 36186715.
2. Bar-Ilan J, Halevi G. Post retraction citations in context: a case study. Scientometrics. 2017;113(1):547-565. https://doi.org/10.1007/s11192-017-2242-0 PMID: 29056790.
3. Schneider J, Ye D, Hill AM, Whitehorn AS. Continued post-retraction citation of a fraudulent clinical trial report, 11 years after it was retracted for falsifying data. Scientometrics. 2020;125(3):2877-2913. https://doi.org/10.1007/s11192-020-03631-1 (not indexed in PubMed: searched by DOI and by title on 23 December 2026, no record found, so no PMID is given).
4. Hendricks G, Tkaczyk D, Lin J, Feeney P. Crossref: the sustainable source of community-owned scholarly metadata. Quantitative Science Studies. 2020;1(1):414-427. https://doi.org/10.1162/qss_a_00022
5. Crossref, Hendricks G, Center for Scientific Integrity, Lammey R. Crossref acquires Retraction Watch data and opens it for the scientific community. 2023. https://doi.org/10.13003/c23rw1d9
6. Ortega JL, Delgado-Quirós L. The indexation of retracted literature in seven principal scholarly databases: a coverage comparison of Dimensions, OpenAlex, PubMed, Scilit, Scopus, The Lens and Web of Science. Scientometrics. 2024;129(7):3769-3785. https://doi.org/10.1007/s11192-024-05034-y
7. Bakker CJ, Reardon EE, Brown SJ, Theis-Mahon N, Schroter S, Bouter L, Zeegers MP. Identification of retracted publications and completeness of retraction notices in public health. J Clin Epidemiol. 2024;173:111427. https://doi.org/10.1016/j.jclinepi.2024.111427 PMID: 38880438.
8. Willinsky J. Open Journal Systems: an example of open source software for journal management and publishing. Library Hi Tech. 2005;23(4):504-519. https://doi.org/10.1108/07378830510636300
9. Inera. Edifix retraction detection and notification. 3 April 2023. https://inera.com/?p=3664 (accessed 12 December 2026; HTTP status 200 again on 23 December 2026).
10. retraction: detect retracted references in documents and bibliographies. R package version 0.1.0. https://cran.r-project.org/package=retraction (accessed 12 December 2026; HTTP status 200 again on 23 December 2026).
11. Bossuyt PM, Reitsma JB, Bruns DE, Gatsonis CA, Glasziou PP, Irwig L, et al. STARD 2015: an updated list of essential items for reporting diagnostic accuracy studies. BMJ. 2015;351:h5527. https://doi.org/10.1136/bmj.h5527 PMID: 26511519.
12. Avenell A, Stewart F, Grey A, Gamble G, Bolland M. An investigation into the impact and implications of published papers from retracted research: systematic search of affected literature. BMJ Open. 2019;9(10):e031909. https://doi.org/10.1136/bmjopen-2019-031909 PMID: 31666272.
13. Bolboaca SD, Buhai DV, Aluas M, Bulboaca AE. Post retraction citations among manuscripts reporting a radiology-imaging diagnostic method. PLoS One. 2019;14(6):e0217918. https://doi.org/10.1371/journal.pone.0217918 PMID: 31194762.
14. Zhu H, Jia Y, Leung SW. Citations of microRNA Biomarker Articles That Were Retracted: A Systematic Review. JAMA Netw Open. 2024;7(3):e243173. https://doi.org/10.1001/jamanetworkopen.2024.3173 PMID: 38512253.
15. Public Knowledge Project. PKP Plugin Gallery, plugins.xml (GetFTR entry). https://github.com/pkp/plugin-gallery/blob/main/plugins.xml (accessed 23 December 2026; HTTP status 200).


## Appendix: STARD 2015 checklist, adapted

**Table 3. Where each STARD 2015 item [11] is addressed. The index test is the plugin status, the reference standard is PubMed's publication type and the participants are publication records. STARD was not written for software articles.**

| Item | Topic | Where, or why not |
|---|---|---|
| 1 | Identified as an accuracy study | Partly: software article; abstract gives accuracy measures |
| 2 | Structured abstract | Abstract |
| 3 | Background and intended use | Sections 1 and 2.1 |
| 4 | Objectives and hypotheses | Purpose in Section 1; no hypothesis or target set |
| 5 | Prospective or retrospective | 3.2: rules written before results; records already published |
| 6, 7 | Eligibility and identification | 3.2 |
| 8, 9 | Setting, dates, sampling | 3.2 and abstract: random samples, 8 December 2026 |
| 10a, 10b | Index test and reference standard | Section 2; PubMed publication type (3.2) |
| 11 | Rationale for reference standard | Section 3.2; weaknesses in Limitations |
| 12a to 13b | Cut-offs and blinding | Not applicable: automated categorical result; only the DOI was passed in |
| 14 | Analysis methods | Proportions with Wilson intervals (3.2) |
| 15, 16 | Indeterminate and missing data | Table 2; 11 records without a DOI passed over |
| 17 | Variability analyses | None; post hoc inspection of misses labelled as such |
| 18 | Sample size | 400, no formal calculation |
| 19 | Flow of participants | Text in Section 3.2 |
| 20 to 22 | Characteristics and timing | Publication years (3.2); year matching; single lookup date |
| 23, 24 | Cross tabulation, estimates, precision | Table 2, Section 3.3 |
| 25 | Adverse events | Not applicable |
| 26, 27 | Limitations and implications | Section 4 |
| 28, 29 | Registration and protocol | Not registered; protocol in Supplementary File 1 |
| 30 | Funding | See Declarations |
