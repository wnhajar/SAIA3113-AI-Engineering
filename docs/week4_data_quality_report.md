# Week 4 — PaperVerify Data Quality, Bias, and Responsible Data Report

**Project:** PaperVerify — AI Research Paper Assistant with Citation Verification  
**Input:** Week 3 `prepared_text.jsonl` in `paperverify_week3_outputs.zip`  
**Assessment status:** Programmatic checks performed on the uploaded 531-record corpus. Original PDF page-level visual inspection and reuse-rights verification remain outstanding.  
**Scope:** Data preparation and responsible-data controls, **not** evaluation of LLM factual accuracy or fairness.

## 1. Data Quality Scorecard

| Dimension | Rating | Measured evidence / limitation | Action |
|---|---|---|---|
| Completeness | 3/5 (structural only) | 531 nonempty text records; 0 missing required provenance fields; all 531 section fields are unassigned | Review missing section information and source-page completeness. |
| Consistency | 4/5 (structural only) | 0 invalid PDF indices; 0 source-hash and URL mapping mismatches | Compare sampled text with original PDFs, especially multi-column pages. |
| Accuracy | N.V. | Original PDF contents and extracted reading order were not compared visually | Spot-check pages, formulae, tables, references and reading order. |
| Timeliness | N.V. | 2020/2021/2023 publication years recorded, but no verified current versions or update policy | Check whether the chosen paper versions are still intended. |
| Uniqueness | 4/5 (exact text only) | 1 exact duplicate after whitespace normalisation among 531 chunks | Quarantine exact duplicates; near-duplicates and version contradictions untested. |

*Ratings describe operational checks on this small input only; they are not scientific content accuracy scores.*

## 2. Validation and Data-Defect Findings

| Rule | Measured failures / warnings | Interpretation | Action |
|---|---:|---|---|
| Nonempty text | 0 | No empty records detected | Hard fail on future occurrence |
| Required source and citation provenance | 0 | Fields present | Hard fail on future occurrence |
| Valid 1-based PDF page index | 0 | Indices within recorded page counts | Hard fail on future occurrence |
| NUL or replacement character | 0 | No such markers found; not proof of accurate extraction | Hard fail / manual review |
| Suspicious whitespace | 0 | No four-space or four-newline runs found | Review on future occurrence |
| Short text (under 100 chars; warning only) | 58 (10.9%) | Length alone cannot distinguish a valid heading from a defect | Manual review |
| Standalone numeric text of ≤5 chars | 19 (3.6%) | Likely pagination noise; requires original PDF inspection | Quarantine provisionally |
| Source hash mismatch | 0 | Consistent with Week 3 manifest | Hard fail on future occurrence |
| Source URL mismatch | 0 | Consistent with Week 3 manifest | Hard fail on future occurrence |
| Unassigned section | 531 (100%) | Chunking did not identify sections | Limitation; add section-aware tagging later |

Validation failure and warning details: `docs/week4_validation_failures.csv`. Thresholds are screening rules, not established ground-truth error labels.

### Manual-review candidates (not original-PDF-confirmed)

| Chunk | Observed text | Finding | Preliminary decision |
|---|---|---|---|
| P001-C00022 | `2` | 1 character(s) | Quarantine pending PDF comparison |
| P001-C00060 | `5` | 1 character(s) | Quarantine pending PDF comparison |
| P001-C00095 | `8` | 1 character(s) | Quarantine pending PDF comparison |
| P001-C00006 | `1 Introduction` | 14 character(s) | Review against PDF; may be a valid short fragment |

These examples were examined as extracted text only. Their source-page interpretation is **provisional** until the original PDFs are reviewed.

## 3. Duplicate and Anomaly Findings

- Exact duplicate chunks detected: **1**; provenance and first-seen chunk IDs retained in `docs/week4_duplicate_review.csv`.
- Provisional numeric-fragment quarantines: **19** unique records. This does not establish that all are definitively page-number noise.
- Retained after exact deduplication and provisional numeric-fragment quarantine: **511** records.
- The provided source hashes describe PDFs processed by Week 3; the original PDF bytes were not included in this ZIP, so visual/source-level extraction fidelity was not rechecked here.
- Near-duplicate paraphrases, text reading order, mathematical symbols, and conflicting paper versions remain unverified.

## 4. Representation, Coverage, and Bias Assessment

| Required area | Expected evidence | Actual evidence | Gap / caution |
|---|---|---|---|
| RAG foundation | Lewis et al. (2020) passages | 174 chunks | One selected research paper only |
| Scientific-paper QA | Dasigi et al. (2021) passages | 117 chunks | Does not represent all QA domains |
| Citation attribution | Gao et al. (2023) passages | 240 chunks | Limited methods and historical period |

**Representation risk (observed source selection):** Three English-language NLP papers exclude other disciplines and languages. **Propagation:** narrow source corpus → limited candidate evidence → retrieval omissions → potential unsupported answers or abstentions. **Mitigation:** explicitly restrict scope, test out-of-corpus questions, add justified papers in future. **System-level test:** Recall@5 and unsupported-claim rate by question category.

**Measurement risk (observed transformation):** Section labels are absent for all chunks, and paragraph-aware chunking at 500 characters may separate claim qualifications. **Propagation:** PDF extraction/chunk boundaries → incomplete context → misleading citations → wrong verification labels. **Mitigation:** compare source pages, implement section-aware token chunking and overlap, keep page anchors. **System-level test:** claim-evidence classification on independently annotated examples.

**Historical risk (potential, not proven):** The selected publications are from 2020–2023; claims about current best-performing models or methods may be stale. **Mitigation:** mark publication dates and reject unsupported claims about current state of the field; verify newer sources before expanding scope.

Chunk distribution is not itself a fairness metric. No user-group outcome fairness was measured.

## 5. Privacy, Consent, Rights/Access, and Data Governance

| Review | Evidence | Status / action |
|---|---|---|
| Source identity | Three titles, source URLs, PDF SHA-256 hashes and page counts in Week 3 manifest | Traceable at file level; full PDF reinspection pending |
| Redistribution rights | Papers have public URLs; explicit licence terms are not documented | **TO VERIFY** before republishing original PDFs or substantial excerpts |
| Personal/sensitive data | Research-paper bibliographic text; no dedicated PII scan performed | **N.V.**; inspect text and avoid processing unnecessary personal data |
| Consent/collection basis | No user-submitted private documents in current static paper corpus | Personal-data consent N/A for these practice inputs, subject to actual data use |
| Updates/retention | Dates and hashes recorded; removal/version policy not yet documented | Define responsible maintainer and version refresh procedure |

Public accessibility does not establish an unrestricted licence.

## 6. Mitigation Plan and Residual Risk

| Issue | Evidence | Action | Owner / timing | Residual risk |
|---|---|---|---|---|
| Numeric fragments | 19 candidate records | Quarantine provisionally; compare original PDF pages | Student, before Week 4 sign-off | Valid content could be removed |
| Duplicate text | 1 exact duplicate | Keep first occurrence; preserve duplicate provenance | Student, Week 4 | Near-duplicates remain |
| Section metadata absent | 531 unassigned | Introduce section-aware tagging and review sample pages | Student, before retrieval evaluation | Misleading excerpt boundaries |
| Extraction fidelity unknown | Original PDF visual comparison not supplied | Inspect title/body/equations/tables on sample pages for each paper | Student, before deployment | Accuracy N.V. |
| Rights uncertain | Licence/redistribution evidence missing | Verify licence and limit sharing pending review | Student, before repository release | Rights uncertainty |
| Corpus coverage narrow | Only 3 English NLP papers | Keep bounded PaperVerify scope; evaluate out-of-scope abstention | Student, Topic 8 | Limited answer coverage |

## 7. Impact on Topic 2 Requirements and Evaluation Criteria

- **FR02 / Evidence Recall@5 ≥80% (proposed):** noisy snippets, source imbalance and lost context can lower evidence retrieval. Not measured here.
- **FR04 / detection P/R/F1 ≥0.80 each (proposed):** truncated qualifications can distort claim-verification labels. Not measured here.
- **FR05 / NFR02 / traceability 100% (proposed):** required source and page fields are structurally present in all 531 records. Correct page-to-claim support remains unverified.
- **RAI01–03:** insufficient or outdated evidence may require explicit abstention. No generation/safety tests occurred in Topic 4.

## 8. Topic 4 Quality Gate Decision

**GO WITH CONDITIONS — for controlled lab-stage processing only**, not for unrestricted retrieval or end-user deployment.

Conditions: (1) verify original PDF extraction quality; (2) review provisional numeric-fragment quarantine; (3) confirm rights before distributing copyrighted material; (4) document section-boundary limitations; and (5) retain unresolved uncertainty in later evaluation. Until these are satisfied, the corpus is **not cleared as an authoritative, production-ready evidence base**.
