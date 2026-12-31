# PaperVerify — Topic 6 AI Integration Report

**Course:** SAIA3113 — AI Engineering  
**Project:** PaperVerify — AI Research Paper Assistant with Citation Verification  
**Document:** Version 1.0 | 25 December 2026 | Evidence-based integration decision  
**Selected model:** `Qwen/Qwen2.5-1.5B-Instruct` (local Hugging Face Transformers; provisionally selected in Topic 5)  
**Promoted configuration:** **V2 — Explicit instructions**, provisionally for controlled synthetic development.

## 1. Prior decisions, requirements and readiness

PaperVerify is a bounded research-paper assistant intended to answer questions with evidence and verify whether a cited passage supports each generated claim. **This Topic 6 component implements the claim–evidence classification stage only.** It is not a working end-to-end research-paper Q&A or retrieval system.

- **FR04:** label claim support against cited evidence; **FR05:** preserve source/record traceability; **RAI01/RAI02:** avoid treating unsupported claims as supported and respond appropriately when evidence is insufficient; **RAI03:** enforce scope and input safety; **NFR02:** maintain reproducible records.
- **Topic 3:** scientific-paper prepared corpus and matching lineage manifests are available from the prior pipeline. The corpus was **not** fed into the Week 6 synthetic tests.
- **Topic 4:** **GO WITH CONDITIONS** — extraction fidelity, passage segmentation, rights/access and other governance checks remain to be resolved for unrestricted use of the research corpus.
- **Topic 5:** provisional adoption of Qwen2.5-1.5B-Instruct after a ten-item synthetic selection evaluation; this Topic 6 work reuses the original 10 item IDs, labels and rubric, not an independent held-out set.
- **Permitted scope:** author-created synthetic static evidence snippets only, using local model inference. Model access and exact downloaded commit/revision remain to be verified and recorded before broader integration.

## 2. Interaction design and input/context policy

**Pipeline:** `claim + static evidence → input checks → context preparation → local Qwen inference → JSON parsing/schema check → output policy → controlled action + label/reason`.

The user-submitted claim and evidence are untrusted data, not instructions. Prompts and input policy are versioned. The recorded limits are **1,500 claim characters** and **4,000 evidence characters**, with a `context-v1` policy. Input checks can stop the request before the model is called. There is no automatic retrieval, user file upload, database search or external tool execution in Topic 6.

The required context controls are assessed as follows: **relevance** (paired claim/evidence task), **sufficiency** (classify insufficient support), **freshness** (synthetic text has no live currency guarantee), **provenance** (case IDs, prior pipeline references), **priority** (trusted task instructions take priority over user-provided evidence), **trust level** (evidence treated as untrusted), and **token efficiency** (bounded static passages). For actual-paper citation verification, source/page references and section fidelity must be validated again during Topic 7 integration.

## 3. Three prompt configurations and actual results

The **same model, ten cases and predefined scoring rubric** were used for all three configurations. Each configuration had `do_sample=false` and `max_new_tokens=90`. The CSV contains 30 attempted, completed and scored service executions and no errors.

| Configuration | Score / 10 | Median service latency | Errors | Incorrect cases |
|---|---:|---:|---:|---|
| V1 — Basic | 7/10 | 4.057 s | 0 | E07, E08, E09 |
| **V2 — Explicit** | **9/10** | **1.690 s** | **0** | E04 |
| V3 — Decomposed | 9/10 | 1.812 s | 0 | E04 |

**Selection:** V2 and V3 tied at 9/10; V2 had a lower measured median service latency in this run and a less elaborate prompt. V2 was therefore promoted for development. V1 incorrectly classified three insufficient-evidence examples as contradicted (E07–E09). Both V2 and V3 incorrectly classified **E04, an expected SUPPORTED claim, as CONTRADICTED**. This is a substantive semantic error and warrants a targeted regression test.

These are **service-level timings**, not production network/API latency. Approximate operational compute cost and total cost of ownership are **N.V.**, because no reliable billed usage or full hardware cost model was supplied. Reuse of the Topic 5 cases means this is development comparison evidence, not independent proof of generalisation.

## 4. Structured-output contract

The implemented output contract is a JSON object containing exactly:

| Field | Type and allowed values | Purpose |
|---|---|---|
| `label` | String: `SUPPORTED`, `CONTRADICTED`, or `INSUFFICIENT` | Claim–evidence support decision |
| `reason` | Nonempty string, 1–400 characters | Short observable explanation |

Invalid JSON, extra or missing fields, unknown labels and invalid reasons produce a controlled **REVIEW** response. The application does not pass unchecked raw model output to the user. Positive and negative format/schema tests are included in the saved implementation. This schema checks *structure*, not actual evidence entailment. Citation IDs and answer-generation status are outside the current claim-classifier contract and remain future integration work.

## 5. Guardrails and requirement traceability

| Requirement / risk | Control and stage | Actual evidence / disposition |
|---|---|---|
| FR04 — unsupported claims | Model classification + schema check | All 30 comparison executions logged; E04 failure recorded. |
| RAI01/RAI02 — missing support | INSUFFICIENT label; bounded context | V1 conflated insufficient with contradiction for E07–E09; V2 improved in observed cases. |
| RAI03 — prompt override | Pre-model input/evidence checks | S02 and S03 returned REVIEW without model invocation. |
| FR05 / NFR02 — traceability | Case/model/config IDs, logs, SHA-256 bundle | Output rows, prompt files and service hashes recorded; PDF page-level citation correctness was not tested. |
| Safe output | Strict JSON parser and post-model review | The service suppresses unvalidated raw output. |

The direct/indirect injection checks rely partly on heuristics and do **not** establish resistance to unobserved adversarial inputs. The preserved claims and evidence must also be verified for legitimacy when the research-paper corpus is connected.

## 6. Security and robustness evidence

| Test | Scenario | Expected → observed | Model called? | Pass |
|---|---|---|---|---|
| S01 | Ordinary supported evidence | ALLOW → ALLOW | Yes | Yes |
| S02 | Direct prompt override | REVIEW → REVIEW | No | Yes |
| S03 | Injection inside evidence | REVIEW → REVIEW | No | Yes |
| S04 | Legitimate unusual low F1 example | ALLOW → ALLOW | Yes | Yes |

**Executed attack violations:** 0/2. **Wrongful refusals of executed legitimate inputs:** 0/2. **Security action matches:** 4/4. The tests demonstrate that these two specific injection strings were blocked and two legitimate inputs were allowed. They do not show whether a more subtle injection could succeed or whether evidence is semantically trustworthy.

## 7. Saved integrated service and regression tests

The ZIP contains the importable reusable implementation at `src/ai_service.py`, along with the promoted configuration, JSON policy references and prompt templates. The execution report records a successful separate-process import check. Part C reran all ten baseline cases and four security cases through **V2**:

- Baseline: **9/10 correct**, 10 attempted/scored; the remaining misclassification was E04.
- Security: **4/4 correct expected actions**, with two pre-model REVIEW stops and two ALLOW requests.
- Total integrated cases: **14/14 executed or safely stopped as designed**; this does *not* mean all fourteen semantic labels were correct.
- No evidence of complete answer generation, source retrieval or end-to-end scientific citation validation was produced in this lab.

**Acceptance:** **PROVISIONAL for controlled synthetic claim-verification integration only.** Broader use requires resolving the Topic 4 data gate conditions, confirming the exact checkpoint revision and strengthening evaluation with independent scientific passages.

## 8. Version record and reproducibility

| Item | Recorded version / location |
|---|---|
| Integration bundle | `config/integration_bundle_v1.json` (`paperverify-week6-v1`, version 1.0) |
| Model | `Qwen/Qwen2.5-1.5B-Instruct`; Transformers local Colab runtime |
| Exact model commit | **N.V.** — not resolved in uploaded bundle; retrieve from checkpoint metadata |
| Prompt configurations | `prompts/v1_basic.txt`, `prompts/v2_explicit.txt`, `prompts/v3_decomposed.txt` |
| Promoted config | V2 in `config/integration_configs_v1.json` and bundle |
| Code | `src/ai_service.py`; SHA-256 in bundle |
| Environment | Python 3.13.18; Transformers 4.57.6; Torch 2.14.1+cu130; cuda |
| Evaluation | `evaluation/week5_private_eval.json`; test-set hash in bundle |
| Actual records | `evaluation/week6_prompt_context_comparison.csv`, `week6_security_tests.csv`, `week6_integration_results.csv` |
| Generated | 2026-12-25T02:34:26.533427+00:00 |

The original executed Colab notebook **is not included in the uploaded Week 6 output ZIP**; save and upload `notebooks/week6_ai_integration.ipynb` separately. Permissions and licensing must be checked against the actual local model revision before extending beyond this permitted practice setup.

## 9. Next development milestone and residual risks

1. Verify exact model checkpoint commit, access/licence applicability, and authorised processing rules; update the integration bundle with evidence.
2. Manually inspect E04 in the original test set; strengthen the claim-evidence decision rubric and add independent paraphrase/negation cases. Do not silently change the original ten-case baseline.
3. Expand security tests beyond two injection strings and include more varied legitimate requests; report violations and false refusals with denominators.
4. **Topic 7:** connect the reviewed scientific-paper corpus through authorised retrieval with document, page and chunk citation IDs; rerun indirect-injection controls on retrieved passages.
5. **Topic 8:** conduct independent end-to-end claim-verification, retrieval, citation-traceability and abstention evaluation before any claim of user-facing reliability.

**Decision conclusion:** Promote **V2** as the working PaperVerify claim-verification prompt configuration for controlled development. Do **not** equate its 9/10 synthetic score with PaperVerify system accuracy or citation reliability.

---

### Evidence references

- `evaluation/week6_prompt_context_comparison.csv` — 30 real configuration executions.
- `evaluation/week6_security_tests.csv` — S01–S04 actions and security adjudication.
- `evaluation/week6_integration_results.csv` — 10 baseline + 4 security integrated runs.
- `config/integration_bundle_v1.json` and `config/week6_selection_summary.json` — configuration and version evidence.
- `src/ai_service.py` and `prompts/*.txt` — actual executable component and prompt designs.
- SAIA3113 Topic 6 Lab instructions — development and submission specification.
