# Week 3 — Data Inventory: PaperVerify

**Course:** SAIA3113 AI Engineering  
**Project:** PaperVerify — AI Research Paper Assistant with Citation Verification  
**Selected pathway:** A — Scientific PDF documents  
**Status:** Project-aligned documentation draft. Source-level checks are **pending execution** of the Week 3 Colab notebook with the three research PDFs.

## 1. Data need and requirements traceability

| Topic 2 requirement | Required data property | Engineering evidence / proposed check |
|---|---|---|
| FR02 — Retrieve relevant passages | Extractable text with document and page provenance | Confirm usable extracted text on all source PDFs; inspect text samples |
| FR04 — Verify cited claims | Stable evidence chunks with identifiable source | Source PDF SHA-256, document ID, page, chunk ID and passage text |
| FR05 — Present supporting citations and evidence | Traceable source URL and reliable page metadata | Validate required metadata on every output record |
| NFR02 — Reproducible evaluation records | Deterministic extraction and recorded versions | Check source/output SHA-256 and repeatability |
| RAI01–RAI02 — Flag unsupported claims / abstain | Reliable evidence boundaries | Audit extraction and coverage; full claim verification occurs later, not in Week 3 |

## 2. Intended document sources

| ID | Source document | Year | Source URL | Format | Access / rights status |
|---|---|---:|---|---|---|
| P001 | Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* | 2020 | https://arxiv.org/abs/2005.11401 | PDF | Public link; redistribution/licence to verify |
| P002 | Dasigi et al., *A Dataset of Information-Seeking Questions and Answers Anchored in Research Papers* | 2021 | https://aclanthology.org/2021.naacl-main.365/ | PDF | Public link; redistribution/licence to verify |
| P003 | Gao et al., *Enabling Large Language Models to Generate Text with Citations* | 2023 | https://aclanthology.org/2023.emnlp-main.398/ | PDF | Public link; redistribution/licence to verify |

**Intended file mapping:** `lewis_2020_rag.pdf` → P001; `dasigi_2021_qasper.pdf` → P002; `gao_2023_alce.pdf` → P003. Confirm actual downloaded PDFs against titles and authors before processing.

## 3. Inspection and quality evidence

| Inspection field | Recorded finding | Status |
|---|---|---|
| PDF page counts | Populate from Colab output / manifest | N.V. — not verified here |
| PDF file sizes | Populate from Colab inventory | N.V. |
| Source SHA-256 hashes | Populate from `data/week3_manifest.json` | N.V. |
| Extractability, document identity | Inspect first pages and titles in Colab | N.V. |
| Text layout/reading order | Manually check at least two page excerpts per PDF | N.V. |
| Missing or empty extraction | Validate after running pipeline | N.V. |

**Do not report a pass** until you have executed the pipeline on the actual PDFs and reviewed its outputs.

## 4. Planned preparation and lineage

Pipeline: **Source → Ingest → Inspect → Clean/chunk → Validate → Record lineage**. The Week 3 notebook compares fixed-size and paragraph-aware **500-character** chunking, preserving PDF page boundaries. Its selected method is an initial classroom preparation strategy, **not** the final 220-token / 40-overlap RAG configuration proposed for PaperVerify.

For each record, preserve `record_id`, `chunk_id`, `document_id`, `title`, `source`, `source_url`, `source_sha256`, `page` (1-based PDF index), `processing`, and `text`. The manifest also records version and output checksums.

## 5. Constraints and responsible data considerations

- The three selected NLP papers form a bounded development corpus; they are not representative of all research fields.
- Public access does not automatically grant unrestricted redistribution rights; verify source terms before committing original PDFs.
- PDF extraction can distort mathematical notation, tables, two-column reading order, references, and figures. Inspect against source PDFs.
- A PDF page index is not necessarily the printed page number. Section labels are not automatically inferred.
- This data-engineering lab does **not** prove retrieval accuracy, citation correctness, or claim verification.
- No personally identifiable or sensitive data are intended in these published research-paper sources; review unexpected content if found.

## 6. Expected Week 3 outputs

- `data/processed/prepared_text.jsonl`
- `data/week3_manifest.json`
- `data/pipeline_v1/documents/prepared_text.jsonl`
- `data/pipeline_v1/documents/pipeline_manifest.json`
- `docs/week3_pipeline_diagram.png`
- `docs/week3_pipeline_decisions.md`

**Finalization action:** After a successful Colab run, replace N.V. entries with actual page counts, bytes, checksums, manual-inspection observations, and any detected exceptions. Keep those entries linked to reproducible notebook evidence.
