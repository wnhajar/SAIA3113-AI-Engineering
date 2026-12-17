# Week 2 — Architecture Decisions (PaperVerify)

**Course:** SAIA3113 — AI Engineering  
**Project:** PaperVerify — AI Research Paper Assistant with Citation Verification  
**Status:** Conceptual architecture and proposed decisions; implementation and experiments are pending.

## 1. Architecture objective

Build a bounded research-paper assistant for undergraduate AI students. Unlike general-purpose chat, it answers English questions against a controlled scientific-paper corpus, provides identifiable supporting passages and uses a claim-level verification stage before releasing answers.

The proposal starts with **three NLP papers**: Lewis et al. (2020), Dasigi et al. (2021) and Gao et al. (2023). User-supplied research-paper PDFs are an intended extension, subject to file validation and rights/privacy controls. These are design choices rather than implemented features.

## 2. Conceptual data and request flow

### Offline: corpus preparation

`Acquired scientific PDFs → Input validation → Text extraction → Cleaning → Section/page-aware chunking → Metadata + stable IDs → Quality checks → Embeddings / retrieval index + linked passage store`

Record document identity, source URL, edition/version when available, extraction date, original page/section when reliable, chunk ID and source fingerprint. Index vectors separately from the text/metadata needed to resolve citations.

### Online: answer and verification

`Question → Input/scope validation → Retrieve evidence passages → Generate draft answer with citation IDs → Identify claims and resolve citations → Verify claim against its cited passage → Release supported claims with evidence; flag/withhold unsupported claims or abstain → Log outcomes`

A standard RAG baseline follows the same pathway **without** the claim-verification gate, enabling a controlled comparison.

## 3. Requirements driving the design

| Requirement | Architecture implication | Planned verification |
|---|---|---|
| FR01 | User-facing question interface and scope/input checks | In-scope and invalid-input cases |
| FR02 | Reproducible document-chunk store and semantic retriever | Evidence Recall@5 |
| FR03 | Grounded answer generation with citation IDs | Answer-correctness rubric |
| FR04 | Separate claim-evidence verification stage | Unsupported-claim detection P/R/F1 |
| FR05 | Citation resolver showing original passage and verification status | Citation traceability audit |
| NFR01 | Bounded corpus and measured online stages | Mean latency ≤ 15 seconds (proposed) |
| NFR02 | Versioned source metadata and structured logs | Evaluation record completeness |
| RAI01 | Unsupported-claim flags / withholding decisions | Unsupported-claim rate **and** coverage |
| RAI02 | Evidence-insufficiency abstention | Correct abstention on labelled cases |
| RAI03 | Request scope guardrail | Scope classification accuracy |

## 4. Architecture decision records

### ADR-01 — Retrieval-augmented generation rather than model training

**Decision:** Use an existing language model with retrieved passages, not training a new foundation model.  
**Rationale:** A small controlled corpus can be updated and inspected separately from the generator; citations can reference identifiable evidence.  
**Trade-offs:** Retrieval can miss evidence; grounded-looking answers can still be unsupported.  
**Status:** Proposed. Evaluation required.

### ADR-02 — Explicit claim-level citation verification

**Decision:** Add a separate verification gate comparing each generated factual claim with its cited passage.  
**Rationale:** A valid source or topical match does not establish that the passage supports the particular assertion.  
**Trade-offs:** Additional latency, false positives/negatives, and potentially reduced answer coverage.  
**Status:** Proposed; verify using independent claim labels.

### ADR-03 — Bounded three-paper initial corpus

**Decision:** Begin with the three papers named in the proposal instead of open-web question answering.  
**Rationale:** Gives a manageable, auditable corpus for a controlled baseline comparison.  
**Trade-offs:** Limited coverage; do not imply knowledge outside the indexed documents.  
**Status:** Proposed sources; PDF acquisition/quality review must be documented separately.

### ADR-04 — Source-aware text preparation and persistent evidence metadata

**Decision:** Store human-readable passages with stable chunk IDs and original document/page/section references where verified, alongside a retrieval index.  
**Rationale:** FR05/NFR02 require claims and citations to be traceable to original evidence.  
**Trade-offs:** Extraction can lose headings and page provenance; chunk boundaries can separate context.  
**Status:** Required design revision relative to the earlier synthetic Week 3 example (which used `page: null`). Do not fabricate page or section fields.

### ADR-05 — Abstention and explicit uncertainty

**Decision:** When evidence is absent, unrelated or insufficient, withhold affected claims and provide an appropriate abstention/status rather than producing an unsupported definitive answer.  
**Rationale:** Supports RAI01–RAI02.  
**Trade-offs:** Conservative verification may reject useful answers; track answer coverage and false refusals.  
**Status:** Proposed.

### ADR-06 — Streamlit interface and session-aware uploaded documents

**Decision:** Propose Streamlit as the interface, with research-paper upload validation and session-scoped storage if document upload is implemented.  
**Rationale:** Lightweight prototype interface supports displaying answers and evidence side by side.  
**Trade-offs:** Requires file-type/size checks, cleanup, privacy protection and governance.  
**Status:** Proposed; no deployed app asserted.

### ADR-07 — Reproducible baseline evaluation

**Decision:** Hold corpus, retriever, generator and questions constant in standard RAG vs PaperVerify evaluation; vary verification and its resulting output policy.  
**Rationale:** Makes the proposed reliability comparison more interpretable.  
**Trade-offs:** Results remain corpus- and model-specific; threshold achievements cannot be assumed.  
**Status:** Planned, 30–50 labelled questions as proposed.

## 5. Data governance and responsible AI dependencies

- The three papers are **publicly accessible candidate sources**, not automatically licensed for arbitrary redistribution. Document publisher/source, version and usage rights before committing raw PDFs publicly.
- Uploaded user documents may carry personal, confidential or restricted material. A future implementation should validate uploads, limit retention, isolate sessions and clarify deletion.
- The Topic 3 pipeline must preserve source hashes and traceability; Topic 4 must investigate empty/corrupt chunks, exact duplicates, missing provenance, source distribution and coverage gaps.
- Retrieval relevance and claim support are different; even supported claims are not independently established scientific truth.

## 6. Planned implementation boundary

A Week 2 **proposal** can specify Python, PDF extraction, section-aware chunking, embeddings, FAISS or equivalent vector retrieval, a generation model, a claim verifier and a Streamlit interface. **This document does not claim those components have been implemented or tested.** No paid model API key is required to justify the design.

## 7. Traceability and change control

- `docs/week2_requirements.md`: requirements and proposed targets.
- `docs/week2_evaluation_criteria.md`: metric definitions, test cases and controlled-comparison plan.
- `docs/week2_architecture_v1.png`: should depict both offline and online pathways with a claim-verification gate.
- `docs/week3_data_inventory.md` and `notebooks/week3_pipeline.ipynb`: will need PaperVerify source data, metadata and verified extraction results.
- `notebooks/week4_quality.ipynb` and `docs/week4_data_quality_report.md`: will review that actual corpus and record unresolved quality/rights limitations.

## 8. Source alignment

Based on the user-supplied **PaperVerify individual proposal and slides**, especially *Objectives and scope*, *Requirements specification*, *Standard RAG vs PaperVerify*, *AI system architecture*, *Data engineering*, and *Data quality and risk controls*. All described implementation decisions remain **planned** unless supported by subsequent execution evidence.
