# Topic 5 final submission checklist

**Independent final review complete. GitHub publication authorised. Model integration acceptance remains HOLD.** The report uses the supplied editable UTM Word file and NG PI ZHEN (A24AI0116). Microsoft Word exported seven total pages, consisting of one cover and six report pages. The owner authorised GitHub publication following independent review. E-Learning submission is performed separately by the owner.

The authority is the official Topic 5 Lab Guide, A1–A5 pp. 4–7, B1–B3 pp. 8–11 and C1–C2 pp. 12–15. The recommended main-report length is 4–6 pages, excluding supporting evidence and appendices. This checklist covers the local coursework requirements and records the approved publication scope.

| Requirement | Corresponding file or evidence | Verification status |
|---|---|---|
| A1 project, intended user, task and input/output contract | Report section 1, `docs/GATEMIND_SCOPE_CURRENT.md` | PASS, local binary Camera 1 PAD with Camera 2 alerts only. |
| A1 at least two actual requirement IDs and architecture | Report section 1 and Table 1 | PASS, FR-02, FR-03, NFR-01, NFR-03 and RAI-01/02/03/05. |
| A1 exact preparation and matching manifests | Report section 1; `evaluation/week5_historical_evidence.json`; `evaluation/week5_model_candidates.json`; `data/week3_manifest.json`; `data/week3_corpus_manifest.json` | PASS for lineage. Original time-series and supplementary text records are distinguished from restricted PAD inputs. |
| A1 Topic 4 gate and permitted alternative | `docs/week4_data_quality_report.md`; `docs/week5_external_data_qualification.md`; `evaluation/week5_external_qualification.json` | PASS within local noncommercial external coursework scope. FYP independent/deployment claims remain HOLD. |
| A2 build, buy, adopt and adapt | Report section 2 | PASS, reuses checkpoints and defers new training and hosted processing. |
| A3 at least three hard constraints | Report section 5, Table 4 | PASS, local processing, binary capability, permitted use and qualified cohort checked before inference. |
| A3 at least two soft priorities before scoring | Report sections 5 and 7; preliminary archived evidence | PASS, task failures and quality, then comparable median latency/effort. |
| A4 at least three candidates for the same task | Report section 3, Table 2; `evaluation/week5_model_candidates.json` | PASS, exact epochs 23, 15 and 16, full checkpoint hashes and pinned source references. |
| A4 developer, capability, access, licence, source and checked date | Candidate register; report sections 3–4 and references | PASS for local documentary route. Unavailable costs and identity evidence are disclosed. |
| A4 all seven engineering axes with evidence | Report section 4, Table 3 | PASS, per-cell evidence citations added while retaining table formatting. |
| A5 hard filters, shortlist and pending measured gates | Report sections 5–7 | PASS, eligibility separated from acceptance. All models fail measured BPCER, and system checks remain unresolved. |
| B1 ten predefined items across three meaningful categories | `evaluation/week5_private_eval.json`; private sealed selection | PASS, four bona fide, three mobile replay and three display replay inputs. |
| B1 ordinary and challenging/risk cases, permitted held-out data | Specification difficulty fields; external qualification | PASS within checked image-overlap scope. Identity, consent records and complete pretraining overlap remain Not Verified. |
| B1 ground truth and scoring defined before execution | Specification; private selection and cohort lock | PASS, publisher folder labels and fixed argmax, with ties assigned bona fide. |
| B2 at least two actual models on the same ten inputs | `evaluation/week5_evaluation_results.csv`; `evaluation/week5_evaluation_summary.json` | PASS, three models, 30 scored forwards, zero execution errors. |
| B2 model/version, output, score, latency and failures | Results CSV, candidate register and summary | PASS, anonymous sample IDs, checkpoint hashes, predictions, spoof scores, correctness, latency and error fields. |
| B2 same runtime and preprocessing recorded | `src/week5_pad_eval.py`; summary; `docs/week5_evaluation_handoff.md` | PASS, CPU FP32, four threads, batch one and existing checkpoint-specific preprocessing. |
| B3 attempted/completed/scored/errors and denominators | Report section 6.1; CSV and summary | PASS, 10/10/10/0 per candidate. Accuracy denominator ten, APCER six attacks, BPCER four bona fide and three inputs per attack category. |
| B3 quality, category results and failure diagnosis | Report sections 6.1 and 7; measured charts | PASS, accuracy 80/80/90%, ACER 25/25/12.5%; all mistakes are bona fide false rejects. |
| B3 median latency, outliers and timing boundary | Report section 6.2; row-level timings and summary | PASS, model-forward medians 61.01/791.51/774.34 ms; first forwards retained; setup, decode and system latency excluded. |
| B3 relevant compute/cost and missing usage | Report section 6.2; runtime summary | PASS, local CPU and zero provider calls recorded. Energy and full TCO Not Verified. |
| B3 acceptance and smallest justified intervention | Report sections 7–9 | PASS, integration HOLD, partial FS-VFM provisional, input/ROI review before any adaptation. |
| C1 all ten report sections | `docs/week5_model_selection_decision_record.docx`, `.pdf` and `.md` | PASS, supplied Word report preserved and Markdown aligned. |
| C1 distinguish observed, inferred, N.V. and Not Tested | Report sections 4–10; qualification | PASS, measured results, historical evidence, source limitations and unresolved system tests stated. |
| C1 recommended 4–6 page main report | Native Word PDF and `evaluation/week5_report_export.json` | PASS, one cover plus six report pages. |
| C2 match Topic 3/4 lineage, exact candidates and genuine execution | Report, manifests, qualification and recorded results | PASS for local review. |
| C2 no restricted media, weights or credentials | Safe file inventory and packages | PASS, facial images, source videos, ROI CSV, original identifiers, weights and credentials excluded. |
| C2 reproducibility, tests and actual notebook outputs | `notebooks/week5_model_selection.ipynb`; runners; requirements; tests | PASS, actual local verification outputs retained. No Colab inference claim. |
| C2 Markdown, native PDF and README links | Report files and `README.md` | PASS, Word export and local links checked. |
| C2 commit and online verification | Existing coursework repository | AUTHORISED following final review. Git history and the publication receipt record the published commit and remote verification. |
| Genuine chart rerun and hash provenance | `src/week5_verify_figures.py`; `evaluation/week5_figure_execution.json` | PASS, existing figure code executed, every bar/table value checked against CSV and command/input/output hashes recorded. |
| Editable document and UTM format preservation | `evaluation/week5_report_export.json`; final DOCX | PASS, logo, styles, fonts, bold/italic properties, spacing, margins, captions, footer and page fields preserved. |
| Microsoft Word export and every-page visual inspection | Final PDF and local rendered pages | PASS after final inspection, seven pages. |
| Three requested submission packages | `SAIA3113_Lab5_PartA.zip`, `SAIA3113_Lab5_PartB.zip`, `week5_model_selection_decision_record.pdf` in Topic 5 Final Review | PASS, local files prepared and hash verified. |

## Submission map

Upload `SAIA3113_Lab5_PartA.zip` to Lab 5 Part A, `SAIA3113_Lab5_PartB.zip` to Lab 5 Part B and `week5_model_selection_decision_record.pdf` to Lab 5 Part C for the respective assignments. The editable DOCX is preserved as the report source and available for review. The official guide's primary report is the individual PDF, with specification, actual outcomes and reproducible runner supplied as applicable. The requested part ZIPs organise those supporting files.

The complete combined ZIP remains available as an optional review copy. Keep private source media and research checkpoints outside every package. The small external cohort cannot establish deployment readiness. Participant consent records and complete pretraining identity overlap remain unverified.
