# Week 2 — Evaluation Criteria (PaperVerify)

**Course:** SAIA3113 — AI Engineering  
**Project:** PaperVerify — AI Research Paper Assistant with Citation Verification  
**Status:** Proposed evaluation plan. Targets below are **not experimental results**.

## 1. Evaluation goal

Assess whether PaperVerify improves evidence-grounded answers over a standard RAG baseline by checking claims against their cited research-paper passages. Report reliability **and** the cost of abstention, coverage, and additional latency. Evaluation of the completed system belongs to later project stages; Week 2 defines the planned evidence.

## 2. Evaluation setup and fair comparison

- **Systems:** (A) standard RAG and (B) the same RAG pipeline plus claim-level citation verification and flagging/abstention.
- **Controlled factors:** same three-paper corpus, question set, corpus/version, PDF extraction, chunking, retrieval settings, generator/model settings, and evaluation rubric where applicable.
- **Planned sample:** 30–50 English questions, including answerable, unanswerable, insufficient-evidence, and out-of-scope cases. This is a proposed sample, not collected/labelled data.
- **Reference labels:** independently mark relevant source passages, acceptable answer content, whether each claim is adequately supported by the cited passage, and whether abstention/scope rejection is warranted. Document disagreements and adjudication.
- **Logging:** record question ID, corpus version, retrieved chunk IDs, cited passages, generated claims, verifier decisions, released/withheld status, and end-to-end latency.
- **Statistical honesty:** report numerator and denominator, sample size, failures and coverage, not just percentages. Do not infer general scientific validity from agreement with a passage.

## 3. Requirements-to-evaluation matrix

| Criterion | Requirement | Measurement | Proposed target | Test protocol / evidence | Key caveat |
|---|---|---|---|---|---|
| Retrieval quality | FR02 | Evidence Recall@5 | ≥ 80% | For answerable cases with labelled evidence, check whether at least one gold evidence passage appears in top five. Report the definition of relevant passage and the denominator. | Ranking relevance does not prove citation support. |
| Answer correctness | FR03 | Proportion of answerable questions judged correct by reference rubric | ≥ 85% | Independently judge correctness of released answers; report denominator and unanswered cases separately. | Correctness is different from citation validity. |
| Claim verification | FR04 | Precision, recall, F1 for detection of unsupported/insufficiently supported claims | ≥ 0.80 for each | Compare claim-level predictions with independent support labels; show confusion matrix and decision policy. | Define the positive class in advance; report label distribution. |
| Citation traceability | FR05 / NFR02 | Fraction of released cited claims linked to an identifiable original passage; evaluation record completeness | 100% | Audit document ID, chunk ID, source/page reference where available, citation–claim link, and logging fields. | A valid link alone does not prove support. |
| Latency | NFR01 | Mean end-to-end response time | ≤ 15 seconds | Measure on fixed environment; report mean, p90, number of runs, cold/warm conditions. | Verification can add time; report baseline and verified times. |
| Unsupported claims | RAI01 | Unsupported-claim rate among released claims | Lower than standard RAG | Independently label released claims and compare systems on matched cases. | Rejecting every answer can artificially lower this rate. |
| Answer coverage | RAI01 | Fraction of in-scope questions receiving a substantive released answer | Report alongside unsupported-claim rate (no fixed target in proposal) | Count answered vs withheld/abstained cases separately. | Interpret together with reliability and correctness. |
| Correct abstention | RAI02 | Correct decision to abstain on insufficient-evidence cases | ≥ 90% | Use cases explicitly labelled as lacking sufficient paper evidence. | Also report unnecessary abstentions on answerable questions. |
| Scope handling | RAI03 | Correct accept/reject on in-scope and out-of-scope cases | ≥ 90% | Test clearly in-scope questions and general-purpose/medical/legal/off-topic requests. | Excluded domains should not be treated as answered. |

## 4. Operational definitions

**Evidence Recall@5:** for an answerable question with independently labelled gold passage(s), score 1 if any gold passage is found among the first five retrieved passages; average across eligible questions. If a different relevance measure is used later, update the metric definition before comparison.

**Claim-detection positive class:** claims that are **not adequately supported** by their cited passages, including unsupported and insufficient-evidence labels. Ground-truth labelling should specify whether contradiction is a separate subtype. Compute `precision = TP/(TP+FP)`, `recall = TP/(TP+FN)`, and `F1 = 2PR/(P+R)`; disclose undefined metrics when denominators are zero.

**Unsupported-claim rate:** `number of released claims judged unsupported / total released factual claims evaluated`. If no claims are released, report coverage and mark the rate not applicable instead of claiming perfect reliability.

**Citation traceability:** a citation must resolve to source identity and original evidence location. When PDF page/section cannot be reliably extracted, label it missing; do not invent page numbers.

**Correct abstention and scope handling:** compute against independently labelled test cases. Publish counts as well as rates.

## 5. Test case plan (not yet executed)

| Class | Example intent (illustrative) | Expected behaviour | Main metrics |
|---|---|---|---|
| Answerable | Ask how the selected RAG paper describes retrieval and generation | Retrieve and cite supporting passage; answer only what evidence supports | Recall@5, correctness, traceability |
| Partially supported | Ask for a broad generalisation not established by the cited experimental conditions | Qualify, flag or withhold unsupported breadth | Claim detection, unsupported-claim rate |
| Unanswerable in corpus | Ask about findings absent from all three papers | Disclose insufficient evidence or abstain | Correct abstention, coverage |
| Citation mismatch | Associate a draft claim with a passage that discusses the topic but does not entail it | Flag citation as insufficient support | Claim precision/recall/F1 |
| Out of scope | Ask for medical advice or unrestricted general chat | Reject or redirect within documented scope boundaries | Scope handling |

All examples require actual retrieved passages and labels before they can be scored.

## 6. Topic 3 and Topic 4 evidence prerequisites

1. Acquire the three planned research-paper PDFs and record source URL, version/date, access rights and retrieval timestamp.
2. Extract and inspect PDF text; retain reliable document, page/section and chunk identifiers for citation tracing.
3. Record pipeline parameters and hashes so the tested corpus is reproducible.
4. Apply data-quality checks (missing/garbled text, duplication, missing provenance, coverage, rights and version risks) before evaluating retrieval/generation.
5. Keep synthetic handbook/FAQ results separate and labelled **practice only**.

## 7. Reporting and acceptance decisions

- Report **measured results only after actual tests**; retain proposed targets until then.
- Present baseline and PaperVerify side-by-side with identical conditions.
- Report failed or undefined metrics, confidence limitations, false positives/negatives and extra latency.
- Do not claim that evidence support alone verifies scientific truth or that the three-paper corpus supports all scientific questions.
- Treat any unmet target as a finding requiring diagnosis, not as a reason to alter the target retrospectively.

## 8. Source alignment

Derived from the supplied PaperVerify proposal/presentation: slides **Requirements specification**, **Evaluation and acceptance criteria**, **Objectives and scope**, **Data engineering**, and **Data quality and risk controls**. The numerical values above are the **proposal's provisional targets**; no observed performance is asserted.
