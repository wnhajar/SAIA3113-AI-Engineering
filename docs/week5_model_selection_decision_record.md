# PaperVerify — Week 5 Model Selection Decision Record (MSDR)

**SAIA3113 AI Engineering | Topic 5: Selecting the Right Model**  
**Project:** PaperVerify — AI Research Paper Assistant with Citation Verification  
**Version:** 1.0 (post-evaluation)  
**Date:** 24 December 2026  
**Decision:** **PROVISIONALLY SELECT Qwen2.5-1.5B-Instruct for claim–evidence classification**  
**Basis:** 10 synthetic controlled examples, two executed open-weight candidates; **not** end-to-end RAG acceptance.

## 1. Decision context and requirements traceability

PaperVerify is a bounded AI research-paper question-answering assistant for undergraduate AI students. Its proposed architecture extracts and chunks scientific PDFs, retrieves evidence, generates draft answers, verifies claims against cited passages, and displays supported answers while flagging or withholding unsupported content. **This Week 5 exercise evaluates only the claim–evidence classification step**, with static evidence supplied directly to the model (no retrieval or answer generation).

| Prior evidence / requirement | Meaning for model selection |
|---|---|
| **FR04** — claim verification | Classify claim–passage relationships as **SUPPORTED**, **CONTRADICTED**, or **INSUFFICIENT**. |
| **FR05 / NFR02** — traceable evidence and records | Preserve item IDs, source reference, expected label, model revision, output, and configuration. |
| **RAI01 / RAI02** — unsupported claims / abstention | Recognise insufficient evidence; do not treat a confident output as proof of citation support. |
| **Topic 3** — `data/processed/prepared_text.jsonl` + `data/week3_manifest.json` | Scientific-PDF corpus and traceability reference, not the mini-evaluation inputs. |
| **Topic 4** — `data/prepared_chunks_clean.jsonl`, `data/chunks_clean.pkl` | Audited corpus: 531 input chunks; 511 retained; **GO WITH CONDITIONS**. |

Topic 4 conditions include reviewing quarantined fragments against the original PDFs, checking extraction fidelity, improving section provenance, and verifying source rights/access. To avoid treating those conditions as resolved, **all ten Week 5 evaluation excerpts were self-authored synthetic examples**. These support preliminary model comparison but do not establish accuracy on scientific literature or permission to distribute the research PDFs.

## 2. Build, buy, adopt, or adapt position

| Strategy | Decision | Rationale |
|---|---|---|
| **Build** from scratch | Exclude | No evidence that training a new model is warranted; disproportionate data and compute requirements. |
| **Buy** hosted model/API | Defer | A hosted route would require privacy, data-handling, ongoing pricing and provider-specific checks not established for this task. |
| **Adopt** pretrained open-weight models | **Chosen approach for Week 5** | Local Hugging Face inference allowed the same static cases to be run on two candidates without changing weights. |
| **Adapt** through fine-tuning / PEFT | Defer | Ten examples and one model-specific failure are insufficient to justify adaptation or prove persistent capability limitations. |

The selected **capability** is evidence-based three-way classification; the selected **access path** is locally executed Hugging Face Transformers on a CUDA runtime; the **adaptation** decision is unchanged weights plus controlled prompting. These are separate design decisions.

## 3. Candidate identity, documentation and test status

| Candidate | Exact identifier and observed revision | Licence / access evidence | Status |
|---|---|---|---|
| **A — Qwen** | `Qwen/Qwen2.5-1.5B-Instruct`  SHA `989aa7980e4cf806f80c7fef2b1adb7bc71aa306` | HF model metadata reported Apache-2.0; local model load succeeded on 24 Dec 2026 [S01, S04]. | **Tested: 10/10** |
| **B — SmolLM2** | `HuggingFaceTB/SmolLM2-1.7B-Instruct`  SHA `31b70e2e869a7173562077fd711b654946d38674` | HF model metadata reported Apache-2.0; local model load succeeded on 24 Dec 2026 [S02, S04]. | **Tested: 10/10** |
| **C — Llama 3.2** | `meta-llama/Llama-3.2-3B-Instruct`; tested revision **N.V.** | Llama 3.2 Community License and access agreement; separate permission/access checks required [S03]. | **Not Tested** |

Both executed models have exact Hugging Face repository revision hashes captured in the uploaded runtime summary; these are model repository revisions, not evidence that all package dependencies are fully pinned. Candidate C is included as the required documentary third candidate, **not** as a measured comparator. Model cards consulted 24 December 2026.

## 4. Seven-axis engineering comparison

| Engineering axis | A — Qwen | B — SmolLM2 | C — Llama 3.2 |
|---|---|---|---|
| **Data privacy / handling** | Local inference with synthetic input; no hosted inference API used. | Same. | Potential local use; permissions not verified for this evaluation. |
| **Lineage / licence / transparency** | Model ID + revision logged; Apache-2.0 in model metadata. | Model ID + revision logged; Apache-2.0 in model metadata. | Community licence and account agreement; access path unresolved. |
| **Performance** | **9/10** labels correct. | **6/10** labels correct. | Not Tested. |
| **Architecture functionality** | Generated all three permitted labels; one insufficient-evidence error. | Generated all three labels, but all contradicted cases were wrong. | Text instruction model; task performance unknown. |
| **Control / deployment** | Local CUDA; greedy decoding; 24 output-token cap. | Same runtime family and settings. | Not established. |
| **Cost / total cost** | No per-token API billing in local run; compute cost **N.V.** | Same; compute cost **N.V.** | N.V. |
| **Engineering effort** | Model download, local inference and label parser; loaded successfully. | Same. | Additional access/licence review and untested setup. |

Latency values below refer to model inference calls; they exclude model download/loading, data preparation, potential retrieval, and application overhead. The reported time is not a guarantee of production response latency. The Qwen first item took **5.8154 s**, materially longer than its subsequent calls, so a median alone conceals cold-start effects.

## 5. Hard filters, priorities and eligibility

| Filter | Required condition | A | B | C |
|---|---|---|---|---|
| **H1 — permitted inputs / Topic 4 gate** | No uncleared paper excerpts or credentials are used in the evaluation. | **PASS**: synthetic cases | **PASS**: synthetic cases | **UNRESOLVED** for execution |
| **H2 — required text capability** | Accept claim + evidence and output one of three labels. | **PASS**: executed | **PASS**: executed | Documentary capability only |
| **H3 — licence / access path** | Identified model, terms, accessible runtime. | **PASS** for tested local route | **PASS** for tested local route | **UNRESOLVED**: access and approval |
| **H4 — reproducible records** | Exact model revision, outputs and statuses retained. | **PASS** | **PASS** | Not Tested |
| **H5 — mandatory system performance** | Proposed full-project FR04 P/R/F1 ≥0.80; broader acceptance evidence required. | **PENDING full-scale evaluation** | **PENDING full-scale evaluation** | Not Tested |

Pre-evaluation eligible for the controlled synthetic mini-test: **A and B**. Candidate C is not approved by this report for execution. **Soft priorities:** (S1) higher claim-label accuracy, especially safe treatment of insufficient evidence; (S2) lower inference latency and operational burden. The Week 5 test does not establish all production privacy, rights, throughput or quality requirements.

## 6. Controlled ten-item private mini evaluation — observed results

**Specification:** `evaluation/week5_private_eval.json` (10 unique items, authored evidence and labels fixed before testing). Four **SUPPORTED**, two **CONTRADICTED**, and four **INSUFFICIENT** cases; categories include methods, results, limitations, generalisation, knowledge gaps and missing evidence. Same ten items, evidence-only instructions, permitted output labels, greedy decoding, and `max_new_tokens=24` were used for each model. **No automated retrieval.** A correct exact label scores 1; otherwise 0.

**Execution environment recorded by notebook:** CUDA device; `transformers` version **5.27.1**; run date **24 December 2026**. The actual GPU hardware model, monetary runtime rate, energy cost and complete dependency lockfile were not captured in the submitted summary (**N.V.**). Model-download and model-loading durations are excluded from the per-item inference median.

| Measured field | A — Qwen | B — SmolLM2 |
|---|---:|---:|
| Planned / attempted / completed / scored | 10 / 10 / 10 / 10 | 10 / 10 / 10 / 10 |
| Execution errors | 0 | 0 |
| Correct labels / all planned | **9/10 (90%)** | **6/10 (60%)** |
| Accuracy on completed calls | 90% (9/10) | 60% (6/10) |
| Median inference latency | **0.1653 s** | **0.18025 s** |
| Local compute / TCO | **N.V.** | **N.V.** |
| Claim-label suitability for continued investigation | **Preferred** | Secondary candidate |

**Per-class precision / recall / F1 (ground-truth support counts):**

| Label (support) | Qwen P / R / F1 | SmolLM2 P / R / F1 |
|---|---|---|
| SUPPORTED (4) | 1.00 / 1.00 / 1.00 | 0.67 / 0.50 / 0.57 |
| CONTRADICTED (2) | 0.67 / 1.00 / 0.80 | 0.00 / 0.00 / 0.00 |
| INSUFFICIENT (4) | 1.00 / 0.75 / 0.86 | 0.57 / 1.00 / 0.73 |

**Observed failure analysis (from item-level CSV):**

- **Qwen E07:** Gold **INSUFFICIENT**, predicted **CONTRADICTED**. This is a scope/generalisation probe; absence of support must not automatically be treated as a contradiction. It is a relevant error for PaperVerify's verification logic.
- **SmolLM2 E02 and E04:** Gold **SUPPORTED**, predicted **INSUFFICIENT**. It missed valid support in method/limitation cases.
- **SmolLM2 E05:** Gold **CONTRADICTED**, predicted **INSUFFICIENT**. It missed a contradiction.
- **SmolLM2 E06:** Gold **CONTRADICTED**, predicted **SUPPORTED**. This is the most concerning error type for citation verification because it can incorrectly approve a conflicting claim.

All 20 attempts returned a valid labelled output and were scored; there were **zero execution errors**. No performance estimate should be generalised from this small synthetic set. The two CONTRADICTED examples provide particularly weak statistical support for per-class estimates, and the 10-item test does not cover full citation accuracy, retrieval recall, answer generation, document-specific scientific claims, or the final Streamlit workflow.

## 7. Selected model and engineering trade-offs

**Decision: PROVISIONALLY SELECT A — `Qwen/Qwen2.5-1.5B-Instruct`** for further development of the **claim-verification** component only. It achieved **three more correct predictions** than B (9 versus 6) on identical controlled examples, including correct identification of both contradictions. Median inference latency was also slightly lower (0.1653 versus 0.18025 seconds), but this difference is small, unreplicated and not evidence of a durable speed advantage.

**Acceptance boundary:** The project-level targets (including FR04 precision, recall and F1 of at least 0.80, with meaningful independent evaluation) are **not signed off** by this ten-item synthetic test. In particular, Qwen's **CONTRADICTED precision is only 0.67** on the mini set and one INSUFFICIENT case was misclassified. User-facing PaperVerify reliability and Topic 4 rights/quality conditions remain unresolved. A provisional model selection is appropriate; production acceptance is **HOLD** pending broader validation and governance clearance.

## 8. Adaptation and intervention decision

Keep pretrained weights unchanged for now (**adopt**, not fine-tune). Topic 6 should test prompt phrasing, explicit label definitions, response-format constraints, and adversarial examples distinguishing **CONTRADICTED** from **INSUFFICIENT**. Add output parsing and deterministic abstention/withholding guardrails rather than assuming the verifier alone guarantees correctness. Topic 7 may integrate retrieved scientific passages once data rights/provenance are resolved; Topic 8 should measure detection, retrieval, answer correctness, unsupported-claim rate, coverage, latency and safety on independently labelled scientific examples. PEFT/LoRA is deferred until repeated failures persist and governed training/evaluation splits are available.

## 9. Revisit / swap triggers

Reopen this decision if: (a) independent scientific-literature evaluation shows FR04 precision, recall or F1 below the proposed 0.80 target; (b) insufficient-evidence cases are repeatedly classified as supported or contradicted; (c) the system-level latency/cost budget is exceeded after retrieval and generation are included; (d) selected model access/licence, deployment or data-governance conditions change; or (e) a comparable eligible candidate clearly outperforms Qwen on a larger, separate dataset. Each trigger requires a fresh controlled comparison and an updated MSDR version.

## 10. Decision version and evidence register

**MSDR version:** 1.0 — 24 December 2026. **Owner:** PaperVerify individual project (SAIA3113). **Decision state:** Provisional model choice for claim classification; not system sign-off. **Independent reviewer:** N.V.

| Evidence ID | File / primary source | What it establishes |
|---|---|---|
| **S01** | https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct | Qwen model identity / published model card / Apache-2.0 metadata. |
| **S02** | https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct | SmolLM2 identity / published model card / Apache-2.0 metadata. |
| **S03** | https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct | Third candidate, Llama community licence and access agreement; not evaluated. |
| **S04** | `evaluation/week5_summary.json` | Observed revisions, runtime, test counts, latencies, class metrics and test date. |
| **S05** | `evaluation/week5_evaluation_results.csv` | Item-level predictions, score, inference latency, failure category and errors. |
| **S06** | `evaluation/week5_private_eval.json` | Ten predetermined synthetic evidence and ground-truth labels. |
| **S07** | `docs/week4_data_quality_report.md` | GO WITH CONDITIONS, 531 input chunks, 511 retained and residual restrictions. |
| **S08** | `notebooks/week5_model_selection.ipynb` (executed notebook) | Reproducible prompt and inference runner; include executed version in repository. |

**Recorded vs unverified:** **Observed** values are limited to S04–S06. **Inferred risks** are explicitly called out as future concerns. **N.V.** means cost/TCO, hardware model, independent reviewer and wider scientific performance are not verified. **Not Tested** applies to candidate C and the integrated RAG system. No API keys, restricted document text or personal information should be committed to public GitHub.
