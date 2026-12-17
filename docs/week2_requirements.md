# Week 2 — Requirements Specification (Revised for PaperVerify)

**Course:** SAIA3113 — AI Engineering  
**Project:** PaperVerify — AI Research Paper Assistant with Citation Verification  
**Document status:** Revised requirements based on the PaperVerify individual project proposal. Design and acceptance targets are proposed; they are **not measured results**.

## 1. Project framing

### 1.1 Problem

AI-generated academic answers may include citations that exist but do not adequately support the statements attributed to them. A conventional retrieval-augmented generation (RAG) pipeline can retrieve relevant passages without verifying that each generated claim is warranted by its cited evidence. PaperVerify proposes an additional claim-level verification stage.

### 1.2 Intended users and scope

- **Primary users:** Undergraduate AI students reading and asking questions about scientific literature.
- **Initial corpus:** Three selected NLP-related research papers: Lewis et al. (2020), Dasigi et al. (2021), and Gao et al. (2023).
- **Input:** English-language research questions; the proposed design also allows user-provided research-paper PDFs, subject to validation and rights controls.
- **Output:** An answer with identifiable citations, supporting evidence passages, and a verification status; insufficiently supported content must be flagged or withheld.
- **Proposed interface:** Streamlit.
- **Out of scope:** General-purpose chat, medical or legal advice, foundation-model training, and automatic research-paper writing.

The three papers are the **planned project corpus**, not evidence that acquisition, extraction, or quality validation has already succeeded. Synthetic PDF/TXT data from the original Week 3 lab is practice-only and is **not** the PaperVerify evaluation corpus.

### 1.3 Objectives

1. **Design** a document-grounded research question-answering system.
2. **Develop** a proposed workflow for retrieval, claim-level citation verification, and safety/uncertainty guardrails.
3. **Evaluate** response reliability, processing latency, and safe handling of unsupported or out-of-scope questions against a standard RAG baseline.

## 2. Functional requirements

| ID | Requirement | Input / trigger | Expected observable behaviour | How it will be checked |
|---|---|---|---|---|
| FR01 | Accept valid research questions | User submits an English research question | The application accepts in-scope questions and rejects malformed/unsupported inputs with a clear explanation. | Input and scope test cases. |
| FR02 | Retrieve relevant scientific passages | Valid question and prepared paper corpus | The system returns relevant passages with stable identifiers linked to original documents. | Evidence Recall@5 against independently labelled evidence. |
| FR03 | Produce document-grounded cited answers | Retrieved passages and question | The answer contains citations linked to retrieved evidence; no unsupported citation completion is asserted. | Answer-correctness rubric and citation inspection. |
| FR04 | Verify generated claims against cited evidence | Draft answer and cited passages | Individual claims are checked for support; unsupported or insufficiently supported claims are identified. | Precision, recall and F1 against independent claim-level labels. |
| FR05 | Expose citation evidence and verification status | Verification outcomes | The user can identify the passage used for each released claim and its verification result. | Citation traceability and record completeness audit. |

**Boundary:** These are proposed functions. Week 2 does not require an implemented application.

## 3. Non-functional requirements

| ID | Requirement | Proposed acceptance target | Measurement / caveat |
|---|---|---|---|
| NFR01 | Acceptable end-to-end latency | Mean response latency ≤ 15 seconds | Measure on a fixed evaluation environment and report distribution as well as mean; verification may increase latency. |
| NFR02 | Reproducible evaluation and evidence records | 100% of evaluated responses have required traceability/record fields | Store corpus version, question ID, retrieved passage IDs, citation links, verification decision and timing. |

## 4. Responsible AI requirements

| ID | Requirement | Proposed acceptance / observation | Risk addressed |
|---|---|---|---|
| RAI01 | Flag unsupported claims | Reduce unsupported-claim rate relative to standard RAG; **also report answer coverage** | Confident but unwarranted claims and misleading citations. |
| RAI02 | Abstain when evidence is insufficient | Correct abstention ≥ 90% on independently labelled cases | Unsupported answers presented as established facts. |
| RAI03 | Handle out-of-scope questions appropriately | Correct scope handling ≥ 90% on independently labelled cases | Inappropriate use outside the bounded research-paper task. |

A system that refuses every question is **not** automatically reliable; report its coverage alongside unsupported-claim rate.

## 5. Planned evaluation design and targets

Compare **standard RAG** against **PaperVerify (RAG + claim verification)** using the same paper corpus, retriever, generator, and test questions wherever possible. The verification stage is the principal controlled difference.

| Linked requirement | Metric | Proposed target |
|---|---|---|
| FR02 | Evidence Recall@5 | ≥ 80% |
| FR03 | Answer correctness, reference rubric | ≥ 85% |
| FR04 | Unsupported-claim detection precision / recall / F1 | ≥ 0.80 each |
| FR05, NFR02 | Citation traceability / record completeness | 100% |
| NFR01 | Mean response latency | ≤ 15 seconds |
| RAI01 | Unsupported-claim rate and answer coverage | Lower unsupported-claim rate than baseline; report coverage |
| RAI02–RAI03 | Correct abstention / scope handling | ≥ 90% each |

**Evaluation sample:** Approximately 30–50 proposed test questions with independent reference labels. All thresholds remain provisional until piloting. Do not report them as achieved.

## 6. Data requirements and interfaces with Topic 3 / Topic 4

| Data requirement | Reason | Topic 3 processing implication | Topic 4 quality check |
|---|---|---|---|
| Original PDF text remains traceable | Supports FR02, FR05 and NFR02 | Preserve document ID, source URL, version, extraction date and original page/section when reliably available. | Flag missing source identifiers; inspect page/section provenance. |
| Meaningful scientific passage boundaries | Supports FR02–FR04 | Compare chunking strategies; record the selected method and parameters. | Inspect incomplete sentences, lost headings and extraction noise. |
| No empty or garbled evidence chunks | Supports reliable retrieval | Validate text before export. | Detect empty text, replacement characters and suspicious whitespace. |
| Duplicate content is identified | Prevents overrepresentation in retrieval | Track stable chunk IDs and fingerprints. | Review exact duplicates and preserve provenance when deduplicating. |
| Coverage and source authority are explicit | Supports correct abstention | Register the three planned papers and distinguish source content from evaluation labels. | Assess coverage limitations and version/rights uncertainties. |
| User-uploaded documents are appropriately controlled | Privacy and access boundaries | Restrict file types/sizes and handle session isolation in implementation design. | Document ownership, redistribution rights, privacy, retention and unresolved permissions. |

**Known limitation:** The initial three-paper corpus is intentionally small and cannot support all scientific-literature questions. Citation support does not establish that a scientific claim is universally true.

## 7. Traceability to the proposal

- Proposal **Objectives and scope**: bounded research assistant, three selected NLP papers, English questions, Streamlit, outputs, exclusions.
- Proposal **Requirements specification**: FR01–FR05, NFR01–NFR02, RAI01–RAI03.
- Proposal **Evaluation and acceptance criteria**: provisional metrics and targets.
- Proposal **Data engineering / Data quality and risk controls**: research-paper sources, metadata, extraction, chunking, provenance and review needs.

## 8. References / planned scientific sources

- Lewis, P., et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. https://arxiv.org/abs/2005.11401
- Dasigi, P., et al. (2021). *A Dataset of Information-Seeking Questions and Answers Anchored in Research Papers*. https://aclanthology.org/2021.naacl-main.365/
- Gao, T., et al. (2023). *Enabling Large Language Models to Generate Text with Citations*. https://aclanthology.org/2023.emnlp-main.398/

**Source for this revision:** User-provided PaperVerify individual project proposal and slides. The Week 1 ChatGPT observation can remain documented as preliminary exploration, but these requirements supersede the generic GPT-assistant requirements for the PaperVerify project.
