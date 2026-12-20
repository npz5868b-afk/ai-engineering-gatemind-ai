# GateMind AI Model Selection Decision Record

SAIA3113 AI Engineering · Semester 1, Session 2026/2027 · NG PI ZHEN (A24AI0116)

The final editable report is [the supplied UTM-format Word document](week5_model_selection_decision_record.docx). Its [PDF](week5_model_selection_decision_record.pdf) was exported with Microsoft Word 16.0. The original cover, logo, styles and page numbering are retained.

## 1. Decision Context and Traceability

GateMind AI is a residential smart-access system. Camera 1 performs identity verification and presentation attack detection (PAD); Camera 2 provides entrance activity alerts only. The PAD component receives an RGB still and returns a bona fide or spoof decision and an uncalibrated score. Face-based unlocking also requires identity, permission and device-health checks. The PIN remains a separate fallback (Proposal Report, 2026).

| Requirement | Selection implication |
|---|---|
| FR-02, FR-03 | Local binary PAD and independent access checks. |
| NFR-01, NFR-03 | System p95 ≤ 2 s and no release under critical faults. |
| RAI-01, RAI-02, RAI-03 | Deny uncertainty; protect biometric data and record consent/deletion. |
| RAI-05 | Report conditions, error rates and sample support. |

Table 1. Requirements and verification boundaries.

The restricted PAD004 JPEG export and paired CelebA-Spoof manifests support the image pathway. PAD008 uses PAD006 ROI records and PAD007A duplicate exclusions; PAD010D uses sealed/train.csv, sealed/val.csv and sealed/seal.json. Topic 3 coursework manifests establish lineage, not PAD inputs. Topic 4 permits controlled development with conditions but holds independent/deployment claims. The 147 exact exclusions do not resolve near-duplicates or 166 label conflicts. The 50,941-image development results are historical, not the new evaluation (Topic 4 report; [E3–E5]).

## 2. Build, Buy, Adopt and Adapt Position

Build: defer new training. Buy: defer hosted processing to protect biometric inputs. Adopt: reuse PAD008 and frozen FS-VFM checkpoints. Adapt: compare the existing partial FS-VFM checkpoint, but defer additional tuning until a governed evaluation identifies a persistent gap. This coursework does not retrain any model.

## 3. Candidate Evidence

All three local checkpoints restored successfully on CPU. The candidate register records complete SHA-256 values, exact access paths and original references; model payloads remain in restricted storage. FS-VFM ViT-B/16 uses a pinned foundation revision and scaler. The frozen arm uses a fitted linear head; partial also updates the final transformer block and normalisation [E1–E5, E9].

| Candidate | Version / hash prefix | Parameters | Tested |
|---|---|---|---|
| PAD008 MobileNetV3-Small | Epoch 23 / 0aa957c78e23 | 3,036,738 | 10/10 |
| Frozen FS-VFM | Epoch 15 / 674a384d94ba | 85,800,194 | 10/10 |
| Partial FS-VFM | Epoch 16 / 35a243148c00 | 85,800,194 | 10/10 |

Table 2. Exact candidate checkpoints and test status.

## 4. Seven-Axis Comparison

| Axis | PAD008 | Frozen FS-VFM | Partial FS-VFM |
|---|---|---|---|
| Privacy | Offline RGB+ROI [E9] | Offline RGB [E9] | Offline RGB [E9] |
| Transparency / licence | Audited research [E1,E3,E4] | Pinned research [E2,E3,E5] | Pinned research [E2,E3,E5] |
| Historical ACER | 0.0368% [E4] | 1.0126% [E5] | 0.3622% [E5] |
| Functionality | Image + ROI [E4] | Full image [E5] | Full image [E5] |
| Control | Local fixed [E4] | Local frozen [E5] | Local partial [E5] |
| Cost / TCO | Smaller model [E9] | Larger model [E9] | Larger model [E9] |
| Operational effort | ROI preparation [E4] | Foundation + head [E5] | Foundation + partial state [E5] |

Table 3. Engineering comparison of candidate models.

Historical results share 50,941 development labels; they reflect different checkpoint selection procedures and cannot establish independent superiority. All candidates avoid API fees; local energy and full TCO remain not verified.

## 5. Hard-Filter Results

| Constraint | All three candidates |
|---|---|
| H1. Local processing | Pass: no provider transmission. |
| H2. Binary RGB PAD | Pass: checkpoint restore verified. |
| H3. Permitted noncommercial use | Pass within declared coursework scope. |
| H4. Ten permitted, unreserved inputs | Pass within checked overlap scope; residual limits recorded. |
| H5. APCER ≤ 5% per group; BPCER ≤ 10% | Fail: every model exceeded BPCER limit. |
| H6. System p95 ≤ 2 s and safe fault response | Unresolved: system test not performed. |

Table 4. Documentary eligibility and measured acceptance.

The soft priorities were lower attack-group errors and fewer failures, followed by lower comparable CPU forward latency and simpler asset handling. The comparison uses fixed decision rules and does not tune thresholds after observing the mini-evaluation scores.

## 6. Private Mini Evaluation

The sealed, ten-item specification covers four bona fide, three mobile replay and three display replay presentations from the AxonData public preview (CC BY-NC 4.0, revision 89d658fffa10ee93cc3010e53741d435fbadd3f6). Source video selection was fixed before inference; each video contributes a real frame at or after its midpoint. Publisher categories supply ground truth. Face boxes were reviewed before inference. All media remain private [E8, E9].

The overlap audit found zero exact matches against 494,189 known development images; six perceptual candidates were reviewed as collisions. Participant consent records, complete upstream pretraining identities and source/session independence remain unverified. The results describe only this small external cohort, not a formal FYP benchmark.

### 6.1 Measured Results and Failure Analysis

Each candidate attempted, completed and scored all ten items (zero technical errors). Accuracy uses ten inputs, pooled APCER uses six spoof inputs and BPCER uses four bona fide inputs. A correct classification scores one; incorrect classifications score zero. All models rejected all six attack frames.

| Model | Accuracy | APCER | BPCER | ACER | Median (ms) |
|---|---|---|---|---|---|
| PAD008 | 80% | 0% | 50% | 25% | 61.01 |
| Frozen | 80% | 0% | 50% | 25% | 791.51 |
| Partial | 90% | 0% | 25% | 12.5% | 774.34 |

Table 5. Measured external coursework performance.

![Measured external coursework comparison](figures/week5/mini_evaluation.png)

Figure 1. External model comparison derived from the recorded evaluation outcomes [E9].

PAD008 and frozen FS-VFM each misclassified two bona fide inputs (PAD02 and PAD04); partial FS-VFM misclassified one (PAD04). Each attack category achieved 0/3 false accepts. One error changes BPCER by 25 percentage points and category APCER by 33.3 percentage points; the sample is too small to validate deployment thresholds.

### 6.2 Runtime and Cost

All candidates ran locally on CPU, FP32, four threads and batch size one. Median latency covers successful forwards after preprocessing. First forwards were retained, including PAD008’s 181.83 ms outlier (median 61.01 ms). File I/O, preprocessing, model loading and access-system processing are excluded. There were no API calls or usage charges. Local energy, operating costs and system p95 are not verified. The comparison does not establish zero total ownership cost.

## 7. Selected Model and Trade-offs

Model integration acceptance remains HOLD. Partial FS-VFM is the provisional candidate for further investigation because its observed ACER is 12.5% and it made one fewer bona fide error. PAD008 is the lightweight comparator: its median forward is approximately 12.7 times faster than partial FS-VFM and its parameter count is smaller. Neither the better external result nor speed overrules failed BPCER acceptance. Actual target-camera performance and the complete access-controller latency remain unresolved.

## 8. Adaptation and Intervention Decision

Retain the fixed checkpoints and thresholds. First review the bona fide false rejects, capture conditions and ROI dependencies. PAD008 uses the full image and reviewed ROI; FS-VFM uses the full image. A stronger comparator or targeted adaptation may be considered only after a governed validation cohort establishes a persistent limitation. No fine-tuning, RAG, API deployment or new FYP training is required for this lab.

## 9. Revisit and Swap Triggers

Quality gap. Review preprocessing and collect authorised validation evidence before changing a model.

New coverage. Record a new protocol before measuring print attacks, mask attacks or video-level temporal performance.

Operational approval. Before integration, verify end-to-end p95 and safe response to critical faults.

Data governance. Pause affected processing if rights, access or provenance change.

## 10. Decision Version and Evidence Sources

Version 2.2 (20 December 2026), NG PI ZHEN (A24AI0116). The three listed model versions were evaluated on the same ten coursework items. The model-integration decision remains HOLD. The external data and results do not change the reserved FYP benchmarks. GitHub publication is approved following independent review. E-Learning submission remains with the owner.

| ID | Evidence source / use |
|---|---|
| E0 | UTM SAIA3113 Topic 5 Lab Guide (pp. 1–15); GateMind AI Proposal Report (2026), pp. 7–18. |
| E1 | Howard et al. (2019), Searching for MobileNetV3; Torchvision licence and documentation. |
| E2 | Wang et al. (2025), Scalable Face Security Vision Foundation Model; pinned release. |
| E3 | Zhang et al. (2020), CelebA-Spoof; dataset terms and Topic 4 quality report. |
| E4 | PAD008B model card; PAD008C final acceptance metrics and predictions. |
| E5 | PAD010D completion handoff, checkpoint hashes and verified predictions. |
| E6 | PAD011 development receipts, PAD012 audit and PAD013B-R2 verification. |
| E7 | Idiap Replay-Attack, controlled Zenodo release; deferred alternative. |
| E8 | AxonData (2026), Face Anti-Spoofing preview, declared CC BY-NC 4.0; external qualification record. |
| E9 | week5_private_eval.json; week5_evaluation_results.csv; summary, notebook and reproducible runner. The figure execution record gives the chart command and hashes. |

Table 6. Evidence and traceability register.

The source dataset card is available at https://huggingface.co/datasets/AxonData/face-anti-spoofing-dataset. Original research payloads, facial media and private source identifiers are excluded from the public deliverables.

[Requirement checklist](week5_submission_checklist.md) · [Candidate register](../evaluation/week5_model_candidates.json) · [Results](../evaluation/week5_evaluation_results.csv) · [Summary](../evaluation/week5_evaluation_summary.json) · [Figure execution and hashes](../evaluation/week5_figure_execution.json) · [Data qualification](week5_external_data_qualification.md)
