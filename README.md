# GateMind AI

**A reliability-aware smart access system for secure facial authentication and entrance activity intelligence.**

Universiti Teknologi Malaysia · SAIA3113 AI Engineering · Topics 1–5

GateMind studies a single entrance with two cameras. The lock-facing camera supports identity verification and presentation attack detection (PAD). The entrance-facing camera tracks people and raises reviewable activity alerts. The access controller independently enforces permission checks. Activity predictions have no authority to unlock the door.

[Current design](#current-design) · [Coursework deliverables](#coursework-deliverables) · [Data and evidence](#data-and-evidence) · [Topic 5 model selection](#topic-5-model-selection) · [Reproduce the coursework](#reproduce-the-coursework)

## Current design

![Planned GateMind architecture showing homeowner face enrollment and permission management, the separate PIN backup and face unlock paths, and Camera 2 alerts without unlock authority](docs/figures/gatemind_current_architecture.png)

| Research track | Objective and features | Project status |
|---|---|---|
| **A · Face verification + PAD** | Camera 1 assesses face quality, verifies identity, and checks for presentation attacks. The access controller can authorize face-based unlocking only after identity, PAD, and independent permission all pass. PIN is a separate backup. | Development evidence exists. Independent face verification and target-camera PAD testing remain open. |
| **B · Entrance activity intelligence** | Camera 2 detects and tracks people in a defined entrance zone. Temporal recognition produces a label, confidence, timestamp, and alert for review. The track studies observable behavior and alert quality. | Activity training and evaluation are on hold until the candidate labels, release and camera/session split can be verified. |

**Homeowner controls (PLANNED).** From the Homeowner App or a computer, the homeowner can use **Add User** to capture multiple face angles. FastAPI records the enrollment under Authorized User Profiles & Permissions. **Manage Permissions** updates existing permissions through FastAPI, and the Access Controller checks those permissions at authentication time. **Review Alerts** uses the separate alerts and status interface. A physical PIN keypad sends its own backup authentication input to the Access Controller.

**Technology stack.** Coursework runs in Python and Jupyter/Colab, with pandas, Pandera and Matplotlib. The planned system uses a local inference computer, FastAPI, homeowner and admin interfaces, an ESP32, a PIN keypad, an electronic or magnetic lock, and optional PIR and door-contact inputs. Hardware and service integration remain pending.

The frozen baseline excludes fingerprint, RFID/NFC, whole-house surveillance, automatic door movement and criminal-intent classification. Fixed rules and XGBoost are comparison approaches. The earlier Topic 1 and Topic 2 submissions record a historical multimodal event-fusion design. [Current scope and requirements crosswalk](docs/GATEMIND_SCOPE_CURRENT.md)

## Coursework deliverables

| Topic | Status | Deliverables |
|---|---|---|
| **1 · Project framing** | Historical coursework preserved | [Observation sheet](docs/week1_observation_sheet.md) · [System map PNG](docs/week1_system_map.png) · [Editable map](docs/week1_system_map.drawio) · [GateMind project scope](docs/week1_project_scope.md) · [References and data sources](docs/week1_references_and_data_sources.md) · [Part A](part-a/README.md), [Part B](part-b/README.md), [Part C](part-c/README.md) |
| **2 · Requirements and architecture** | Historical V1 design and evaluation criteria preserved | [Requirements](docs/week2_requirements.md) · [Evaluation criteria](docs/week2_evaluation_criteria.md) · [Submitted architecture PNG](docs/week2_architecture_v1.png) · [Editable architecture](docs/week2_architecture_v1.drawio) · [Decisions and traceability](docs/week2_architecture_decisions.md) |
| **3 · Original Pathway F** | Historical time-series pipeline with saved outputs | [Notebook](notebooks/week3_pipeline.ipynb) · [Inventory](docs/week3_data_inventory.md) · [Pipeline diagram](docs/week3_pipeline_diagram.png) · [Decisions](docs/week3_pipeline_decisions.md) · [Part B output](data/processed/prepared_timeseries.csv) and [lineage](data/week3_manifest.json) · [Part C output](data/pipeline_v1/timeseries/prepared_timeseries.csv) and [run manifest](data/pipeline_v1/timeseries/pipeline_manifest.json) |
| **3 · Supplementary Pathway A** | Colab-verified document corpus for Topic 4 | [Notebook](notebooks/week3_corpus_handoff.ipynb) · [Handoff guide](docs/week3_corpus_handoff.md) · [JSONL](data/prepared_chunks.jsonl) · [PKL](data/chunks.pkl) · [Corpus manifest](data/week3_corpus_manifest.json) |
| **4 · Quality and responsible data** | Seven official deliverables verified locally and in the saved Colab run | [Notebook](notebooks/week4_quality.ipynb) · [Validation CSV](docs/week4_validation_failures.csv) · [Duplicate review CSV](docs/week4_duplicate_review.csv) · [Coverage figure](docs/week4_coverage_by_source.png) · [Eight-section report](docs/week4_data_quality_report.md) · [Clean JSONL](data/prepared_chunks_clean.jsonl) · [Clean PKL](data/chunks_clean.pkl) |
| **5 · PAD model selection** | Three models evaluated on ten external inputs. Further validation required before integration. | [Decision record](docs/week5_model_selection_decision_record.md) · [Evaluation specification](evaluation/week5_private_eval.json) · [Measured results](evaluation/week5_evaluation_results.csv) · [Notebook](notebooks/week5_model_selection.ipynb) |

<details>
<summary>View the original Topic 1–3 figures</summary>

### Topic 1 · Group system map

The group mapped its assigned system, ChatGPT, and labelled observed behavior and conceptual assumptions.

![Submitted Topic 1 conceptual system map of ChatGPT](docs/week1_system_map.png)

### Topic 2 · Submitted GateMind V1 architecture

This historical figure traces the earlier multimodal design to the Topic 2 requirements.

![Submitted Topic 2 GateMind V1 conceptual architecture](docs/week2_architecture_v1.png)

### Topic 3 · Original Pathway F pipeline

The time-series exercise uses synthetic energy readings to demonstrate preparation, checks and lineage.

![Submitted Topic 3 Pathway F time-series data pipeline](docs/week3_pipeline_diagram.png)

</details>

## Data and evidence

**Pipeline.** Topic 3 Pathway F preserves the original time-series exercise. The supplementary Pathway A selects project-authored Markdown with source lineage, compares chunking methods, and exports matching JSONL and PKL. Topic 4 checks provenance, validates and profiles the records, reviews flagged cases, checks exact duplicates, and exports the cleaned pair.

| Topic 4 check | Verified result |
|---|---:|
| Prepared records | 16 |
| Reviewed records retained | 16 |
| Historical-context warnings reviewed | 7 |
| Hard failures | 0 |
| Exact text duplicate groups | 0 |

The warnings identify historical context. All flagged records received a documented Retain decision. Exact duplicates use hashes of whitespace-normalized text. The chart shows document coverage by source. [Quality summary](docs/week4_quality_summary.json) · [Review decisions](docs/week4_review_decisions.json) · [Data provenance](data/README.md)

![Bar chart of the 16 reviewed document chunks from four source documents](docs/week4_coverage_by_source.png)

### Research evidence and limits

| Research data | Verified evidence and limit |
|---|---|
| **CelebA-Spoof PAD** | The audit documents exact JPEG overlap and label conflicts in development data. Independent target-camera evaluation and deployment claims remain on hold. |
| **DigiFace-1M P1** | The audit verifies disjoint synthetic identity splits. Independent resident testing remains unverified. |
| **MEVA candidate** | Entrance fit, the relevant release, audited labels and camera/session isolation need evidence before training or evaluation. |

The document checks establish an auditable coursework handoff. Hardware integration, biometric model accuracy and field readiness need separate verification. [Aggregate visual-data evidence and source references](docs/week4_visual_evidence.json) · [Quality gates](docs/week4_data_quality_report.md#8-topic-4-quality-gate-decision)

## Topic 5 model selection

GateMind evaluated three existing Camera 1 PAD checkpoints on ten external AxonData preview inputs, using four bona fide images, three mobile replay frames and three display replay frames. PAD008 and frozen FS-VFM achieved 80% accuracy and 25% ACER. Partial FS-VFM achieved 90% accuracy and 12.5% ACER. All scored ten inputs without technical errors. Every candidate exceeded the proposed BPCER limit, so integration acceptance remains **HOLD**. Partial FS-VFM is the preferred candidate for further evaluation.

![Measured external coursework PAD results](docs/figures/week5/mini_evaluation.png)

The local noncommercial run used fixed checkpoints and argmax, with no tuning. Source and overlap checks support this small coursework scope. Complete identity independence and participant consent records remain unverified. [Decision record](docs/week5_model_selection_decision_record.md) · [Editable Word report](docs/week5_model_selection_decision_record.docx) · [Word-exported PDF](docs/week5_model_selection_decision_record.pdf) · [Executed notebook](notebooks/week5_model_selection.ipynb) · [Specification](evaluation/week5_private_eval.json) · [Results](evaluation/week5_evaluation_results.csv) · [Summary](evaluation/week5_evaluation_summary.json) · [Qualification](docs/week5_external_data_qualification.md) · [Runner and reproduction](docs/week5_evaluation_handoff.md)

The [historical development chart](docs/figures/week5/historical_development_comparison.png), [candidate register](evaluation/week5_model_candidates.json) and [restore receipt](evaluation/week5_checkpoint_audit.json) retain the earlier measured evidence. The external run leaves formal FYP benchmarks reserved.

The model selection report presents the methodology, comparative results and technical decisions. [Official requirement checklist](docs/week5_submission_checklist.md) · [Figure execution and hashes](evaluation/week5_figure_execution.json) · [Word export and format preservation](evaluation/week5_report_export.json)

## Reproduce the coursework

1. Use Python 3.10+ and install the pinned dependencies with `python -m pip install -r requirements-week4.txt`.
2. Run the supplementary Topic 3 notebook, then the Topic 4 notebook. In local Jupyter, skip the first Colab-only upload cell in each notebook. In Colab, provide the full coursework layout as described in the handoff guide.
3. From the repository root, run `python -m unittest discover -s tests -v`. Use the saved Colab outputs and quality summary to compare the results.

[Colab setup and data contract](docs/week3_corpus_handoff.md#google-colab) · [Corpus builder](src/coursework_corpus.py) · [Quality checks](src/coursework_quality.py) · [Visual evidence builder](src/coursework_visual_evidence.py) · [Regression tests](tests/test_week3_week4_handoff.py)

## Data stewardship

Keep raw faces, videos, embeddings, credentials and restricted sample-level records in approved storage. Use the JSONL for inspection and load the bundled PKL only from a trusted coursework checkout. Confirm public redistribution permission for excerpts and audit material before release. The saved Colab upload widgets retain Google’s copyright notice. [Google Colab Apache 2.0 license](docs/third_party/google-colab-apache-2.0.txt)
