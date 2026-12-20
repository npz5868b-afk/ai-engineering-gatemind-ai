# GateMind AI Model Selection Decision Record

SAIA3113 AI Engineering · Semester 1, Session 2026/2027 · NG PI ZHEN (A24AI0116)

## 1. Decision Context and Traceability

GateMind AI is a residential smart-access system. Camera 1 performs identity verification and presentation attack detection (PAD), while Camera 2 generates entrance activity alerts. The PAD model receives an RGB image and returns a bona fide or spoof prediction with an uncalibrated score. Face-based access also requires identity, permission and device-health checks. PIN authentication provides a separate fallback (Proposal Report, 2026).

| **Requirement** | **Selection implication** |
|---|---|
| FR-02, FR-03 | Local binary PAD and independent access checks. |
| NFR-01, NFR-03 | System p95 ≤ 2 s and no release under critical faults. |
| RAI-01, RAI-02, RAI-03 | Deny uncertainty; protect biometric data and record consent/deletion. |
| RAI-05 | Report conditions, error rates and sample support. |

*Table 1. Requirements and verification boundaries.*

The image pipeline uses the PAD004 JPEG export and the corresponding CelebA-Spoof manifests. PAD008 uses PAD006 face-region annotations and PAD007A duplicate exclusions. PAD010D uses sealed/train.csv, sealed/val.csv and sealed/seal.json. Topic 3 records document data lineage. The Topic 4 quality assessment permits controlled development with conditions and identifies unresolved near-duplicates and 166 label conflicts after 147 exact exclusions. Historical results on 50,941 development images are reported separately from the external evaluation [E3–E5].

## 2. Build, Buy, Adopt and Adapt Position

Training a new model was deferred because suitable trained checkpoints were available. Hosted services were excluded to keep biometric inputs local. The evaluation adopted PAD008 and frozen FS-VFM and compared them with an existing partially fine-tuned FS-VFM checkpoint. Further adaptation is deferred until additional validation identifies a consistent performance limitation.

## 3. Candidate Evidence

The three models were loaded on CPU using the recorded checkpoints. The candidate register contains complete SHA-256 hashes, checkpoint paths and original references. FS-VFM ViT-B/16 uses a fixed foundation revision and scaler. The frozen model has a trained linear classification head. The partially fine-tuned model also updates the final transformer block and normalisation layer [E1–E5, E9].

| **Candidate** | **Version / hash prefix** | **Parameters** | **Tested** |
|---|---|---|---|
| PAD008 MobileNetV3-Small | Epoch 23 / 0aa957c78e23 | 3,036,738 | 10/10 |
| Frozen FS-VFM | Epoch 15 / 674a384d94ba | 85,800,194 | 10/10 |
| Partial FS-VFM | Epoch 16 / 35a243148c00 | 85,800,194 | 10/10 |

*Table 2. Exact candidate checkpoints and test status.*

## 4. Seven-Axis Comparison

| **Axis** | **PAD008** | **Frozen FS-VFM** | **Partial FS-VFM** |
|---|---|---|---|
| Privacy | Offline RGB+ROI [E9] | Offline RGB [E9] | Offline RGB [E9] |
| Transparency / licence | Audited research [E1,E3,E4] | Pinned research [E2,E3,E5] | Pinned research [E2,E3,E5] |
| Historical ACER | 0.0368% [E4] | 1.0126% [E5] | 0.3622% [E5] |
| Functionality | Image + ROI [E4] | Full image [E5] | Full image [E5] |
| Control | Local fixed [E4] | Local frozen [E5] | Local partial [E5] |
| Cost / TCO | Smaller model [E9] | Larger model [E9] | Larger model [E9] |
| Operational effort | ROI preparation [E4] | Foundation + head [E5] | Foundation + partial state [E5] |

*Table 3. Engineering comparison of candidate models.*

The historical results use the same 50,941 development labels, but the checkpoints were selected through different procedures. This limits direct comparison of their development performance. Inference required no API payments. Local energy use and total operating costs were not measured.

## 5. Hard-Filter Results

| **Constraint** | **All three candidates** |
|---|---|
| H1. Local processing | Pass: no provider transmission. |
| H2. Binary RGB PAD | Pass: checkpoint restore verified. |
| H3. Permitted noncommercial use | Pass within declared coursework scope. |
| H4. Ten permitted, unreserved inputs | Pass within checked overlap scope; residual limits recorded. |
| H5. APCER ≤ 5% per group; BPCER ≤ 10% | Fail: every model exceeded BPCER limit. |
| H6. System p95 ≤ 2 s and safe fault response | Unresolved: system test not performed. |

*Table 4. Documentary eligibility and measured acceptance.*

Selection prioritised lower attack-group error rates and fewer technical failures, followed by lower median CPU inference latency and simpler implementation. Decision rules were fixed before evaluation, and thresholds were retained throughout the comparison.

## 6. Experimental Evaluation

The evaluation used four bona fide images, three mobile replay frames and three display replay frames from the AxonData public preview, licensed under CC BY-NC 4.0 at revision 89d658fffa10ee93cc3010e53741d435fbadd3f6. Source files were selected before inference. Each video contributed one real frame at or after its midpoint. Publisher categories supplied the reference labels, and face regions were annotated before inference. All images were processed locally [E8, E9].

The overlap check found no exact matches against 494,189 known development images. Six perceptual-hash candidates were identified as collisions after comparison of image content. Participant consent records, complete pretraining identities and source/session independence remain unverified. The ten-sample external cohort provides a limited comparison across the three selected categories.

### 6.1 Measured Results and Failure Analysis

Each model attempted, completed and scored all ten samples without technical errors. Accuracy was calculated over ten inputs, APCER over six spoof inputs and BPCER over four bona fide inputs. Correct predictions received a score of one and incorrect predictions zero. All three models correctly rejected the six replay frames.

| **Model** | **Accuracy** | **APCER** | **BPCER** | **ACER** | **Median (ms)** |
|---|---|---|---|---|---|
| PAD008 | 80% | 0% | 50% | 25% | 61.01 |
| Frozen | 80% | 0% | 50% | 25% | 791.51 |
| Partial | 90% | 0% | 25% | 12.5% | 774.34 |

*Table 5. Measured external coursework performance.*

![Measured PAD model comparison](figures/week5/mini_evaluation.png)

*Figure 1. External model comparison derived from the recorded evaluation outcomes [E9].*

PAD008 and frozen FS-VFM each misclassified two bona fide samples, PAD02 and PAD04. Partial FS-VFM misclassified PAD04. Each replay category had zero false accepts among three samples. A single error changes BPCER by 25 percentage points and category APCER by 33.3 percentage points. These small denominators limit conclusions about deployment performance.

### 6.2 Runtime and Cost

All models ran on CPU using FP32, four threads and batch size one. Median latency covers successful forward passes after preprocessing. Initial forward passes were included, with PAD008 recording an outlier of 181.83 ms relative to its 61.01 ms median. Timing excludes file I/O, preprocessing, model loading and access-system processing. There were no API calls or usage charges. Energy consumption, total operating costs and end-to-end system p95 were not measured.

## 7. Selected Model and Trade-offs

Partial FS-VFM is the preferred candidate for further evaluation because it achieved 12.5% ACER and made one fewer bona fide error than the other models. PAD008 remains a useful lightweight comparator, with fewer parameters and a median forward time approximately 12.7 times faster than partial FS-VFM. All three models exceeded the 10% BPCER threshold. Further validation of target-camera performance and complete access-system latency is required before integration.

## 8. Adaptation and Intervention Decision

The current checkpoints and decision thresholds should be retained during further validation. The next step is to examine bona fide false rejections, capture conditions and face-region preprocessing. PAD008 uses the full image and an annotated face region, whereas FS-VFM uses the full image. Further model adaptation should be considered only if additional labelled validation data confirm a persistent performance limitation.

## 9. Revisit and Swap Triggers

**Quality gap.** Examine preprocessing and validate performance on additional labelled samples before changing the model.

**New coverage.** Define a new evaluation protocol for print attacks, mask attacks or video-level temporal performance.

**System validation.** Measure end-to-end p95 latency and verify the response to critical faults before integration.

**Data governance.** Reassess data use if licensing, access conditions or provenance change.

## 10. Decision Version and Evidence Sources

The model selection decision is based on the comparison of three PAD models using the same ten evaluation samples. Partial FS-VFM is identified as the preferred candidate for further evaluation due to its lower ACER. However, further validation is required before system integration because the BPCER exceeds the established acceptance threshold. Decision record version 2.3 (20 December 2026).

| **ID** | **Evidence Source** |
|---|---|
| E0 | SAIA3113 Topic 5 Lab Guide and GateMind AI Proposal Report (2026). |
| E1 | Howard et al. (2019). *Searching for MobileNetV3*. |
| E2 | Wang et al. (2025). *Scalable Face Security Vision Foundation Model*. |
| E3 | Zhang et al. (2020). *CelebA-Spoof: Large-Scale CelebFaces Anti-Spoofing Dataset*. |
| E4 | MobileNetV3-Small model configuration and performance records. |
| E5 | Frozen and partially fine-tuned FS-VFM model configurations and performance records. |
| E6 | Previous model development and validation records. |
| E7 | Idiap Replay-Attack Database. |
| E8 | AxonData (2026). *Face Anti-Spoofing Dataset*. |
| E9 | Evaluation specification, experimental results and implementation notebook. |

*Table 6. Evidence sources for model selection.*

The evaluation samples were obtained from the [AxonData Face Anti-Spoofing Dataset](https://huggingface.co/datasets/AxonData/face-anti-spoofing-dataset). The evaluation results and implementation code are documented in the [GateMind AI repository](https://github.com/npz5868b-afk/ai-engineering-gatemind-ai).
