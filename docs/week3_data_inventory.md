# Week 3 — Data Inventory

**Course:** SAIA 3113 — AI Engineering  
**Project:** GPT-Based AI Information Assistant: Response Reliability, Limitations, and Safety Evaluation  
**Selected preparation pathway:** A — PDF/TXT (synthetic practice)  
**Status:** Source files inspected from the supplied dataset pack; ingestion into Google Colab **not yet verified** (last reported notebook output: `Input count: 0`).  

## A1 — Topic 2 Requirements → Data Needs

| Topic 2 requirement | Needed data or evidence | Selected source | Justification and limitation |
|---|---|---|---|
| FR1 / NFR1 — factual answers and correctness | A small set of known factual statements for practising text extraction and source tracking | `student_handbook_demo.pdf` | Contains explicit example statements. It supports a **data preparation exercise**, not evidence that the proposed assistant meets its ≥85% answer-correctness target. |
| FR3 / RAI3 — communicate uncertainty when recent facts cannot be verified | Source identification, version information, and awareness of document limitations | Both PDF and TXT | Demonstrates retaining document identity and recognizing that example data are not current authoritative sources. It does **not** test real-world information freshness or uncertainty-disclosure performance. |

The PDF/TXT pathway is used as a **temporary synthetic practice pathway**. If document-backed fact checking becomes part of the implemented application, it should later use appropriately licensed, authoritative, dated reference materials. The current general-purpose GPT assistant scope does not establish that document retrieval is mandatory for every task.

## A3–A4 — Source Inventory and Inspection

| Source ID | Filename / origin | Type and purpose | Version / date / owner | Access / rights | Inspection evidence |
|---|---|---|---|---|---|
| S01 | `student_handbook_demo.pdf` — Topic 3 Dummy Dataset Pack | PDF; simulated handbook text for extraction, cleaning, and chunking | **2026 Demo Edition**; **Teaching Team** (as stated inside the PDF) | Supplied for course practice. Public redistribution licence **not established**; check before publishing source on GitHub. | **1 page**, **1,705 bytes**, extractable text. Four sections: Registration, Attendance, Graduation, Academic Support. |
| S02 | `faq_demo.txt` — Topic 3 Dummy Dataset Pack | UTF-8 plain text; simulated FAQ entries for text ingestion and source inspection | Version/date **not specified**; supplied in the same teaching pack | Supplied for course practice. Public redistribution licence **not established**; check before publishing source on GitHub. | **171 bytes**, readable plain text; two Q&A entries: course information → course catalogue, and graduation rules → faculty office. |

### Sample content observed

- **S01:** “Students should check prerequisite information before enrolling.” The PDF also states that graduation checks include completion of required credits.
- **S02:** “Where do I find course information?” → “Refer to the course catalogue.”

### Ingestion observations and limitations

1. **S01:** Text extraction succeeds for the supplied PDF. It is short and text-based, but page/section boundaries can be lost by a whole-document chunking strategy. The basic Topic 3 starter exporter sets page metadata to `null`; it does **not** preserve page-level provenance.
2. **S02:** The text is directly readable, including `Q:` and `A:` markers. Chunking could separate a question from its answer if boundaries are chosen poorly.
3. **Data authenticity:** Both files are explicitly **synthetic** and are **not** actual university regulations, real-world performance observations, or evidence of ChatGPT's correctness.
4. **Colab checkpoint:** These files were inspected from the provided uploads. Colab ingestion remains **pending** until the notebook shows both files under `/content/week3_project/data/raw/` and Cell 3 reports a non-zero input count. Do not report a successful Colab ingestion yet.

## Source fingerprints (local uploaded copies)

| Source ID | SHA-256 checksum |
|---|---|
| S01 | `3dc6270e4a2d072afe07502c27c0bb71a2305bf2e020f01cc86fe96d7950ec5e` |
| S02 | `05461ed704d8c8cf8b7a609e2b4b4e7cb800a7fe16a68fe5805546a7b3e2f43f` |

Hashes help identify these exact files; they do not prove source authority or usage permission.

## Selected Processing Plan (Part B)

- **Ingest:** Explicitly select PDF and TXT source paths; do not automatically choose the first file of a given extension.
- **Inspect:** Confirm non-empty extracted text, check section/Q&A boundaries, and record filenames and file sizes.
- **Prepare:** Compare **fixed-size 500-character chunks** against **paragraph-aware 500-character chunks**. Inspect actual chunk previews and choose the method that better preserves coherent text units.
- **Validate:** Verify non-empty content, record counts, required metadata, and the exported file's readability.
- **Store:** Export the selected document records to `data/processed/prepared_text.jsonl` using the relevant Topic 3 code.
- **Lineage:** Register input/output relationships and generate `data/week3_manifest.json`. Record source identity, SHA-256 checksums, method, and known provenance limitations.
- **V1 rerun:** Repeat the document pipeline in Part C, save its output and `pipeline_manifest.json` under `data/pipeline_v1/documents/`, and run the required repeatability check.

**Planned output is not an achieved result.** No prepared-data counts, validation pass, or pipeline repeatability result is claimed before the relevant Colab cells run.

## Next evidence to add after running Colab

- Cell 3 input listing and exact relative paths for both files.
- Cell 5A1 extraction count and fixed-vs-paragraph-aware chunk samples.
- Cell 5A2 selected method, exported record count, and validation output.
- B3 comparison and observed trade-off.
- Cells 6A/6B saved lineage-manifest verification.
- Cells 8A/9 successful pipeline execution and repeatability results.
