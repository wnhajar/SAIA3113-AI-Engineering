# Week 3 — Pipeline Engineering Decisions: PaperVerify

**Project:** PaperVerify — AI Research Paper Assistant with Citation Verification  
**Status:** Design decisions and documented acceptance checks. **No actual three-paper results claimed until Colab execution.**

## 1. Requirement-driven design

| Requirement | Pipeline implication |
|---|---|
| FR02 — Relevant passage retrieval | PDF extraction and chunks sufficiently readable for downstream semantic indexing |
| FR04 — Claim–citation verification | Each passage must point to its original document and PDF page |
| FR05 — Display source evidence | Include deterministic chunk IDs and source URL |
| NFR02 — Reproducible records | Record SHA-256 source/output hashes, input identity, version and transformations |
| RAI01–RAI02 — Flag unsupported claims and abstain | Identify gaps and corrupted extraction rather than presenting missing evidence as reliable |

## 2. Source selection

The intended development corpus comprises three NLP research PDFs: Lewis et al. (2020) on RAG; Dasigi et al. (2021) on QASPER; Gao et al. (2023) on citation-supported generation. These match the PaperVerify individual project proposal. See `week3_data_inventory.md` for identifiers and URLs.

**Current measured results:** N.V. — execute `notebooks/week3_pipeline.ipynb` with the three source PDFs and check `data/week3_manifest.json`.

## 3. Workflow and pipeline classification

`3 paper PDFs → PyMuPDF ingestion → text/page inspection → normalization and chunk comparison → output validation → JSONL and lineage manifests`

This is **batch ETL**: extract local PDF text, transform it to auditable text records, and load JSONL only after validation. Streaming is unnecessary for three static research papers; any later user-upload ingestion would be triggered as a separate session-scoped batch.

## 4. Preparation methods and decision

- **Method A:** fixed 500-character chunks within each PDF page. Easy to implement but may split sentences and paragraphs abruptly.
- **Method B (selected for Week 3):** paragraph-aware 500-character chunks within each page. Attempts to retain local context; long paragraphs may still split.
- **Why:** This meets the lab's method-comparison goal and maintains source-page provenance.
- **Trade-off:** Character counts are not token counts. This is distinct from PaperVerify's proposed final 220-token chunks with 40-token overlap. Selection is an engineering hypothesis, not proof of better retrieval performance.
- **Comparison results:** N.V. pending notebook run; record per-paper chunk counts and sample boundary observations.

## 5. Data contracts / checks

| Stage | Contract / validation | Failure handling |
|---|---|---|
| Source acquisition | Three readable PDF files, confirmed correct title/author mapping | HOLD and re-acquire any missing, corrupt, or mismapped PDF |
| Extraction | Page-by-page nonempty text, inspect multi-column reading order | Flag failures for manual review; don't silently replace text |
| Transformation | Nonempty chunks with stable IDs and 1-based PDF page indices | Hard-fail structurally invalid output |
| Metadata | Document ID, title, source URL, PDF name, page, hash and chunk ID present | Reject missing/invalid records |
| Lineage | Source SHA-256 and output SHA-256 match the saved manifest | Reprocess and review mismatch |
| Repeatability | Same inputs and settings produce same JSONL content checksum | Investigate nondeterminism |

## 6. Technical choices and trade-offs

- **PyMuPDF:** Local PDF reading without model API keys; extraction cannot guarantee correct equations, tables or multi-column reading order.
- **JSONL:** Human-auditable, one record per chunk; larger than binary storage but easy to validate.
- **SHA-256 provenance:** Detects byte changes and helps track exact versions; does not prove source credibility.
- **Page-level linkage:** Suitable preliminary citation location, but no full section detection or precise sentence span offsets yet.
- **No embeddings / FAISS / LLM in this week:** The Topic 3 lab focuses on data engineering. Semantic retrieval and verification are later stages.

## 7. Responsible data and coverage

The current source set is three NLP papers chosen to study RAG, scientific QA and citations. It is not a broad AI research benchmark. Document owner/licensing terms must be checked before redistributing PDFs. Store only authorized originals and prepared records; review source metadata, retention, and downstream access controls.

## 8. Failure scenarios and mitigation

1. **Wrong/corrupt/empty PDF:** stop the pipeline, verify title and file mapping, re-acquire source, rerun.
2. **Lost page or source provenance:** reject chunk export, fix extraction/metadata, rerun checks.
3. **Reading-order or equation corruption:** manual visual comparison with original pages, flag sections for reprocessing.
4. **Checksum mismatch or non-repeatability:** hold the generated output and investigate changes in source bytes, versions, or processing settings.

## 9. Required evidence before marking complete

- Verified source identities, page counts, file sizes, full source SHA-256 checksums.
- Actual chunking comparison and chosen output count.
- Validated `prepared_text.jsonl` and `week3_manifest.json`.
- Part C repeatability test and pipeline manifest.
- Manual observations of text extraction limitations.

**Status: READY TO RUN; output-specific quality findings remain N.V.**
