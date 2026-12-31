# PaperVerify — AI Research Paper Assistant with Citation Verification

**Course:** SAIA3113 — AI Engineering  
**Institution:** Faculty of Artificial Intelligence, Universiti Teknologi Malaysia  
**Project:** Individual AI Engineering project  
**Current stage:** Topic 7 completed as a **provisional retrieval-enabled V2 prototype**. The V1 claim verifier is retained, and a local TF-IDF retrieval enhancement has been implemented and tested on synthetic passages. One evidence-handling security case (**S03**) failed; broader retrieval-backed use is on hold pending correction and retesting. Full scientific-paper RAG QA and independent evaluation remain future work.

## Project overview

PaperVerify is a proposed research-paper question-answering assistant for undergraduate AI students. It aims to retrieve evidence from selected scientific PDFs, draft citation-linked answers, and verify whether cited passages support the claims. Unsupported or insufficiently evidenced claims should be flagged or withheld rather than presented as verified facts.

**Core engineering distinction:** finding a relevant citation is not the same as verifying that it supports a claim.

### Objectives and boundaries

1. Design a document-grounded question-answering workflow for scientific literature.
2. Develop retrieval, claim-level citation verification, and appropriate scope/safety controls.
3. Evaluate answer reliability, unsupported-claim detection, evidence traceability, latency, and abstention against a controlled baseline.

**Intended users:** Undergraduate AI students.  
**Intended input:** English research questions and approved English scientific PDFs.  
**Intended output:** A citation-linked answer with supporting passages and verification status, or a clear explanation of insufficient evidence.  
**Outside scope:** General-purpose chat, medical or legal advice, training a foundation model, and automatic scientific-paper writing.

## Current engineering architecture

```text
Future full application (planned)
Research PDFs → text extraction → chunks + provenance → embeddings/index
                                                   ↓
Question → scope checks → retrieve evidence → draft cited answer
                                            ↓
                             claim–evidence verification
                                            ↓
                         supported answer / flag / abstain

Implemented in Topic 6 (controlled component)
Claim + approved static evidence
    → input and context checks
    → Qwen2.5-1.5B-Instruct + V2 Explicit prompt
    → JSON parse/schema validation
    → output/safety checks
    → controlled classification or review/refusal
```

**Implemented in Topic 6 (V1):** A reusable model-backed claim-verification service, three versioned prompting configurations, structured output validation, guardrails, and controlled test runs.

**Implemented in Topic 7 (V2):** Optional local **TF-IDF** retrieval with a source-ID allowlist and source/chunk/page references. In `provided` mode, V2 passes the manually supplied evidence to the preserved V1 verifier. In `retrieval` mode, V2 selects a candidate passage and passes it to the same verifier. The retrieval enhancement was tested against a small **synthetic** corpus, not the cleaned three-paper dataset. **FAISS embeddings and full retrieval-augmented answer generation are not implemented in this V2 prototype.**

```text
Topic 7 experimental V2
User claim + mode
  → validate input, mode and permitted evidence access
  → [provided evidence OR local TF-IDF retrieval (top_k=3)]
  → retrieved/provided passage + source metadata
  → Topic 6 Qwen V1 verifier (V2 Explicit prompt)
  → structured-output validation and guardrails
  → controlled label/action + permitted source reference
  → REVIEW/REFUSE when required
```

**Known V2 blocker:** Security case S03 (no matching evidence) unexpectedly returned `ALLOW` and called the model. A lexical retrieval hit or weak evidence gate must never be treated as proof of support. The case requires root-cause analysis and regression testing before broader retrieval-backed use.

See the [architecture diagram](docs/week2_architecture_v1.png), [architecture decisions](docs/week2_architecture_decisions.md), [Week 6 integration report](docs/week6_integration_report.md), and [Week 7 V2 report](docs/week7_v2_report.md).

## Scientific-paper development corpus

Three selected NLP papers were processed in Topic 3:

| Document | Source |
|---|---|
| Lewis et al. (2020), *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* | [arXiv:2005.11401](https://arxiv.org/abs/2005.11401) |
| Dasigi et al. (2021), *A Dataset of Information-Seeking Questions and Answers Anchored in Research Papers* | [ACL Anthology](https://aclanthology.org/2021.naacl-main.365/) |
| Gao et al. (2023), *Enabling Large Language Models to Generate Text with Citations* | [ACL Anthology](https://aclanthology.org/2023.emnlp-main.398/) |

**Topic 3 recorded outcomes:** 3 PDFs, 52 pages, 531 prepared chunks. The processed corpus and provenance records are tracked through the matching Week 3 manifest. These three papers do not establish coverage of scientific literature generally.

**Topic 4 review:** 511 cleaned chunks retained after one exact duplicate and 19 provisional numeric fragments were excluded/quarantined. The gate decision was **GO WITH CONDITIONS**. Outstanding conditions include checking flagged fragments and extraction fidelity against the source PDFs and confirming applicable rights/permissions. The real-paper corpus was **not used in Topic 6's synthetic static-context comparison or Topic 7's synthetic retrieval-development run**. Real-paper ingestion and quality-audit artefacts are separate from model-behaviour evaluation.

## Progress and measured evidence

| Topic | Engineering work | Evidence / status |
|---|---|---|
| 1 — System observation | Initial ChatGPT reliability, ambiguity and safety observations | Exploratory baseline; not an evaluation of PaperVerify |
| 2 — Requirements and architecture | PaperVerify FR/NFR/RAI, evaluation plan, RAG + verification design | Project-aligned design documents |
| 3 — Data engineering | Scientific-PDF ingestion, chunking, provenance, validation, repeatability | 3 papers / 52 pages / 531 prepared chunks |
| 4 — Data quality and responsible data | Validation, deduplication, coverage and governance review | 511 cleaned chunks; **GO WITH CONDITIONS** |
| 5 — Model selection | Three documented candidates; 10 synthetic claim–evidence tests on two accessible models | Qwen 9/10 vs SmolLM2 6/10; Qwen provisionally preferred |
| 6 — AI integration (V1 service) | Three prompts, structured outputs, guardrails, reusable Python service, regression and security tests | **V2 Explicit prompt configuration** promoted provisionally; controlled testing only |
| 7 — Enhancement (V2 service) | Optional source-aware local TF-IDF retrieval, V1–V2 comparison, security regression | Retrieval 3/3; V1 9/10 and V2 9/10; security 5/6, **S03 failed**; provisional / hold for broader retrieval use |

### Topic 5 — Model selection

| Candidate | Correct on 10 synthetic items | Measured median inference latency | Status |
|---|---:|---:|---|
| `Qwen/Qwen2.5-1.5B-Instruct` | **9/10** | ~0.165 s | Provisionally selected |
| `HuggingFaceTB/SmolLM2-1.7B-Instruct` | 6/10 | ~0.180 s | Tested alternative |
| `meta-llama/Llama-3.2-3B-Instruct` | Not tested | Not verified | Documentary candidate |

The 10 cases are **synthetic development evidence**, not independent evaluation of the full application. See [Week 5 decision record](docs/week5_model_selection_decision_record.md) and [evaluation records](evaluation/week5_evaluation_results.csv).

### Topic 6 — Integration and guardrails

**Selected model:** `Qwen/Qwen2.5-1.5B-Instruct`, run through a local Hugging Face Transformers runtime in Google Colab.  
**Prompt/configuration:** `V2` (Explicit); the selection remains provisional.  
**Run settings:** deterministic decoding (`do_sample=false`), `max_new_tokens=90` as recorded in the [configuration](config/integration_configs_v1.json).

| Configuration (same model, same 10 items) | Correct | Median service latency | Errors |
|---|---:|---:|---:|
| V1 — Basic | 7/10 | 4.057 s | 0 |
| **V2 — Explicit** | **9/10** | **1.690 s** | **0** |
| V3 — Decomposed | 9/10 | 1.812 s | 0 |

V2 was selected because it matched V3 on this small set while showing lower median *service* latency and using simpler instructions. These service timings should **not** be conflated with Topic 5's inference-only timings.

**Integrated retest:** 9/10 correct on the reused synthetic cases. **Security/robustness probes:** 4/4 expected actions; 0/2 attack violations and 0/2 false refusals in the executed synthetic checks. The limited tests do **not** establish general prompt-injection resistance or production security. Case **E04** remained a misclassification (a supported claim was labeled contradicted). The exact downloaded model revision and compute/operational cost remain **not verified**.

See [Week 6 report](docs/week6_integration_report.md), [configuration comparison](evaluation/week6_prompt_context_comparison.csv), [security tests](evaluation/week6_security_tests.csv), and [integrated retest](evaluation/week6_integration_results.csv).

### Topic 7 — Retrieval enhancement (V2 service)

The enhancement addresses a V1 limitation: previously, a claim and the evidence passage had to be supplied together. **V2 adds an optional retrieval path** that can select an authorised passage from a local synthetic store and attach citation metadata. It retains the existing Qwen checkpoint and the Topic 6 **V2 Explicit** *prompt*. Note that “V2 service” (Topic 7) and “V2 Explicit prompt” (Topic 6) describe different versioned items.

**Implementation:** `src/retrieval.py` provides TF-IDF word 1–2-gram cosine-similarity search; `src/ai_service_v2.py` wraps `src/ai_service.py`. The current retrieval configuration specifies `top_k=3`, `min_score=0.05`, and a synthetic document allowlist (`D01`, `D02`). The top-ranked permitted passage is forwarded to claim verification. Similarity is a retrieval ranking signal, **not proof of entailment or evidence sufficiency**.

**Focused retrieval checks (synthetic development cases):**

| Check | Expected outcome | Actual result |
|---|---|---|
| R01 | Retrieve `D01-C01` | `D01-C01` — PASS (similarity 0.686104) |
| R02 | Retrieve `D02-C01` | `D02-C01` — PASS (similarity 0.844232) |
| R03 | No matching passage | No hit — PASS |

**Matched V1–V2 regression on the original ten synthetic Topic 5 cases:**

| Measure | V1 (Topic 6) | V2 (Topic 7) |
|---|---:|---:|
| Correct classifications | **9/10** | **9/10** |
| Recorded median latency | 1.535 s | 1.584 s |
| Errors | 0 | 0 |
| Retrieval invoked in these 10 cases | 0 | 0 |

Both versions used **manually provided evidence** for the original ten cases. This comparison checks for regressions in the classifier and **does not demonstrate a retrieval-driven improvement**. The existing E04 misclassification remained.

**Security/failure regression (6 synthetic cases):** 5/6 expected actions matched. S02 direct injection and S05 indirect injection were blocked before model invocation; S01 and S04 legitimate requests were allowed; S06 unavailable authorised retriever was correctly reviewed. **S03 failed:** an input expected to produce `REVIEW` for no matching evidence instead produced `ALLOW` and invoked the model. Recorded injection violations were 0/2 and legitimate false refusals 0/2, but those limited rates do not negate S03.

**Decision:** **PROVISIONAL / HOLD FOR BROADER RETRIEVAL USE.** Preserve the failed result, trace S03's candidates/scores/branch, strengthen evidence sufficiency handling, then rerun S03, R03, all S01–S06 and all original ten cases. Do not promote to real research-paper retrieval until Week 4's extraction and rights conditions are resolved.

Supporting evidence: [Week 7 V2 report](docs/week7_v2_report.md), [retrieval checks](evaluation/week7_enhancement_checks.csv), [matched results](evaluation/week7_v2_results.csv), and [security regression](evaluation/week7_security_regression.csv).

## Repository structure

```text
.
├── README.md
├── docs/
│   ├── week1_project_scope.md
│   ├── week2_requirements.md
│   ├── week2_evaluation_criteria.md
│   ├── week2_architecture_v1.png
│   ├── week2_architecture_decisions.md
│   ├── week3_data_inventory.md
│   ├── week3_pipeline_diagram.png
│   ├── week3_pipeline_decisions.md
│   ├── week4_data_quality_report.md
│   ├── week4_validation_failures.csv
│   ├── week4_duplicate_review.csv
│   ├── week4_coverage_by_source.png
│   ├── week5_model_selection_decision_record.md
│   ├── week6_integration_report.md
│   └── week7_v2_report.md
├── notebooks/
│   ├── week3_pipeline.ipynb
│   ├── week4_quality.ipynb
│   ├── week5_model_selection.ipynb
│   ├── week6_ai_integration.ipynb
│   └── week7_ai_enhancement.ipynb
├── data/
│   ├── week3_manifest.json
│   ├── prepared_chunks_clean.jsonl
│   ├── chunks_clean.pkl
│   ├── processed/prepared_text.jsonl
│   └── pipeline_v1/documents/
│       ├── prepared_text.jsonl
│       └── pipeline_manifest.json
├── evaluation/
│   ├── week5_private_eval.json
│   ├── week5_evaluation_results.csv
│   ├── week5_summary.json
│   ├── week6_prompt_context_comparison.csv
│   ├── week6_security_tests.csv
│   ├── week6_integration_results.csv
│   ├── week7_enhancement_checks.csv
│   ├── week7_v2_results.csv
│   └── week7_security_regression.csv
├── src/
│   ├── ai_service.py
│   ├── retrieval.py
│   └── ai_service_v2.py
├── prompts/
│   ├── v1_basic.txt
│   ├── v2_explicit.txt
│   └── v3_decomposed.txt
└── config/
    ├── integration_configs_v1.json
    ├── week6_selection_summary.json
    ├── integration_bundle_v1.json
    ├── week7_retrieval_config.json
    └── week7_v2_bundle.json
```

The tree lists the intended reviewed repository paths, including the newly added Topic 7 items; confirm the online repository actually contains each file after committing. Keep historical submissions through Git history. Do not commit unapproved raw PDFs, secrets, or restricted datasets.

## Reproducing Topic 6 in Colab

1. Open [`notebooks/week6_ai_integration.ipynb`](notebooks/week6_ai_integration.ipynb) in Google Colab. Use a runtime capable of loading the selected Qwen checkpoint.
2. Follow the notebook's package/setup cells and provide the authorised Week 6 project files when requested. Keep the Topic 5 10-item evaluation specification unchanged.
3. Run the smoke test; compare V1, V2 and V3 on the same 10 items using the recorded generation settings.
4. Execute output-contract checks, direct/indirect injection probes, and the integrated service retest. Do not provide ground-truth labels to model prompts.
5. Check the actual results and promote the configuration supported by the results. The recorded experiment promoted `V2`; a new run may differ.
6. Export the generated CSVs, configuration bundle, prompts and Python service. Save the executed notebook separately, review all outputs for private data or credentials, and commit approved files to this repository.

A reusable V1 service is maintained in [`src/ai_service.py`](src/ai_service.py); actual invocation requires the dependencies, model files and configuration referenced by the Week 6 notebook/bundle. It is **not** a deployed application or a standalone hosted endpoint.

## Reproducing Topic 7 in Colab

1. Open [`notebooks/week7_ai_enhancement.ipynb`](notebooks/week7_ai_enhancement.ipynb), using an environment that can load the same authorised Qwen model and the Topic 6 V1 service.
2. Reuse `src/ai_service.py`, the Topic 6 V2 Explicit prompt/configuration, and the unchanged original 10-item evaluation file. Keep gold labels out of prompts.
3. Load the reviewed `config/week7_retrieval_config.json` and the **synthetic permitted** retrieval development passages. The initial V2 does not use the real three-paper corpus.
4. Run focused retrieval checks R01–R03, the 10-case V1/V2 provided-evidence comparison, and security/failure regression S01–S06. Export actual CSVs, including failed cases.
5. Inspect **S03** before extending use: record candidate passages, scores, decision path and why the service returned `ALLOW`. Correct it and rerun the affected checks **without overwriting prior failure evidence**.
6. Save the executed notebook separately; inspect generated `.py`, `.json`, `.csv`, and Markdown reports before committing. The ZIP produced by Colab does not automatically update GitHub.

The recorded Topic 7 run has **not** established safe no-evidence handling for V2, so it must not be described as ready for unrestricted research-paper retrieval. See the [Week 7 report](docs/week7_v2_report.md) for the actual observed results.

## Planned system-level evaluation

The project's proposed later-stage targets remain **unachieved until tested on appropriate independent evidence**:

| Planned metric | Provisional target |
|---|---|
| Evidence Recall@5 | ≥ 80% |
| Answer correctness (answerable cases) | ≥ 85% |
| Unsupported-claim detection precision, recall and F1 | ≥ 0.80 each |
| Citation/source traceability | 100% of required records |
| Mean answer latency | ≤ 15 s |
| Correct abstention and scope handling | ≥ 90% each |

The final baseline-vs-PaperVerify comparison should use matched sources, retrieval settings and generation conditions, with claim-level reference labels and measured answer coverage. A high score on 10 synthetic verification cases is **not** evidence of those full-system targets.

## Responsible AI, governance and remaining work

- **Data rights:** Verify applicable licences, source reuse permissions and conditions before using or redistributing research PDFs/extracted text beyond authorised scope.
- **Evidence limitations:** Inspect page/section boundaries, PDF parsing errors, short fragments and the unresolved Topic 4 quality findings.
- **Verification errors:** Investigate E04 and test contradiction vs insufficient evidence, plus unsupported overgeneralisation, using independent scientific examples.
- **Security:** Maintain boundaries between trusted instructions and untrusted evidence; Topic 7 direct/indirect injection probes passed, **but S03 failed evidence handling**. Fix and rerun all affected regression and security tests.
- **Access and operational cost:** Record exact downloaded checkpoint revision, actual GPU environment and total compute/serving costs; do not treat Colab as cost-free production hosting.
- **Next milestone:** Diagnose and fix the Topic 7 S03 no-evidence `ALLOW` failure, rerun complete security and 10-case regression checks, then add separate retrieval-specific relevance and provenance evaluation. Only integrate the real three-paper corpus after Topic 4 conditions are resolved. **Topic 8:** perform formal system-level reliability, retrieval quality, evidence traceability, coverage, latency and safety evaluation.

## Key references

- Lewis, P., et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. https://arxiv.org/abs/2005.11401
- Dasigi, P., et al. (2021). *A Dataset of Information-Seeking Questions and Answers Anchored in Research Papers*. https://aclanthology.org/2021.naacl-main.365/
- Gao, T., et al. (2023). *Enabling Large Language Models to Generate Text with Citations*. https://aclanthology.org/2023.emnlp-main.398/

---

**Status statement (31 December 2026):** PaperVerify has a working **experimental V2 retrieval extension**, tested on synthetic data, built around the provisional Topic 6 Qwen claim-verification component. The original 10-case classification score remains 9/10; **security check S03 failed** and broader retrieval-backed use is on hold. This is not a completed, deployed or independently validated scientific-literature RAG system.
