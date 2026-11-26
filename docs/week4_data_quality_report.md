# GateMind AI data quality, bias and responsible data report

SAIA3113 AI Engineering · Topic 4 · Local review copy

## 1. Data Quality Scorecard

The assessment covers the supplementary written evidence, local Face/PAD audit records, and MEVA as an activity candidate. Scores apply to the named use. Scale: 5 means the defined control is demonstrated across this audit scope, 4 means it is demonstrated with manageable limitations, 3 means partial evidence, 2 means a material control remains unresolved, and 1 means available evidence establishes a critical failure. N.V. means Not Verified. Links point to generated evidence or named source records.

| Dimension | Written evidence | Face/PAD research data | Activity research data | Evidence and action |
|---|---|---|---|---|
| Completeness | 4 | 3 | N.V. | The paired written exports include all 16 selected source spans. The design is documented for both cameras, with operational data gaps. PAD and P1 have development manifests, while independent representative coverage remains N.V. [Corpus manifest](../data/week3_corpus_manifest.json) · [Visual evidence](week4_visual_evidence.json) |
| Consistency | 5 | 2 | N.V. | JSONL and PKL agree on every text, ID and metadata value. PAD folder and annotation labels conflict. P1 has consistent recorded counts and disjoint synthetic identities. MEVA camera/session splits are unavailable. [Quality summary](week4_quality_summary.json) · [Visual evidence](week4_visual_evidence.json) |
| Accuracy | 4 for extraction | N.V. for ground truth | N.V. | All selected text matches indexed source spans. Manual inspection identifies context dependencies. PAD labels need adjudication, P1 cannot establish resident accuracy, and activity time boundaries require review. [Review ledger](week4_review_decisions.json) · [Visual evidence](week4_visual_evidence.json) |
| Timeliness | 4 | N.V. | N.V. | Current and historical scope tags distinguish applicability, with seven historical context warnings. The visual records name audit versions. Appropriateness to current hardware and candidate release versions needs verification. [Validation CSV](week4_validation_failures.csv) · [Current scope](GATEMIND_SCOPE_CURRENT.md) |
| Uniqueness | 4 for exact text | 2 for PAD / 4 for P1 identity IDs | N.V. | No exact-normalised text groups. PAD has validated development overlap in exported JPEGs. P1 split identity overlap is zero. Semantic uniqueness, real-person cross-source independence and camera/session leakage remain unverified. [Duplicate CSV](week4_duplicate_review.csv) · [Visual evidence](week4_visual_evidence.json) |

## 2. Validation and Data-Defect Findings

Pandera evaluated 16 actual records. Hard-fail occurrences were 0 and warning occurrences were 7. Short/noisy flags and malformed or missing fields were absent under the implemented checks. The historical-context flags are valid exceptions. Counts are per rule with all input records as the denominator. [Executable notebook](../notebooks/week4_quality.ipynb) · [Rule results](week4_quality_summary.json) · [Failure and warning rows](week4_validation_failures.csv)

| Rule | Observable condition and rationale | Result | Decision and evidence |
|---|---|---|---|
| text_present | Nonempty string after stripping. Evidence requires usable text. | 0/16 (0%) | Hard fail → Quarantine |
| no_invalid_char | No replacement or disallowed control characters. Corruption can change meaning. | 0/16 (0%) | Hard fail → Quarantine |
| metadata_complete | Exact required fields and expected types. Missing fields break traceability, and extra fields can expose unrelated information. | 0/16 (0%) | Hard fail → Quarantine |
| source_version | Allowlisted repository-relative source and nonempty version. A reviewer needs an identifiable snapshot. | 0/16 (0%) | Hard fail → Quarantine |
| valid_id | Stable GM ID in the expected format and identical metadata ID. Review joins need a stable key. | 0/16 (0%) | Hard fail → Quarantine |
| unique_id | Exactly one occurrence per ID. Repeated IDs make dispositions ambiguous. | 0/16 (0%) | Hard fail → Quarantine |
| source_hash | Valid lowercase SHA-256 that matches the source file. Hash drift compromises provenance. | 0/16 (0%) | Hard fail → Quarantine |
| source_lineage | Full record agrees with regenerated text, span and metadata. A valid-looking hash alone cannot establish traceability. | 0/16 (0%) | Hard fail → Quarantine |
| short_or_noisy | At least 80 characters, word content, and no runs of four spaces or line breaks. This review heuristic screens for headings and formatting debris. | 0/16 (0%) | Warning → Further Review |
| current_context | Current scope marker. Historical material needs explicit reuse limits. | 7/16 (43.75%) | Warning → Retain after review. `real-current_context-010` through `real-current_context-016`. |

The deterministic inspection included 10 records. The architecture continuation begins mid-sentence and the pipeline table continuation omits column headings. Both can be interpreted in the indexed source section. The current scope crosswalk also identifies historical targets as provisional. These findings concern context and formatting rather than corrupted source text. [Manual sample and notes](week4_review_decisions.json)

| Case | Evidence and interpretation | Decision |
|---|---|---|
| `real-current_context-010` | Historical requirements protocol proposes grouping by participant/session and reporting uncertainty. Both practices support future evaluation with revised labels. | Retain as historical evaluation guidance. |
| `real-current_context-013` | Historical architecture passage starts with a sentence continuation. The immediately preceding span supplies its context. | Retain and consult the complete section when quoting. |
| `real-current_context-015` | Two genuine processing controls continue a Markdown table without repeating its headings. The previous span explains the columns. | Retain under historical pipeline scope. |
| `real-current_context-016` | The synthetic exercise summary records a missing reading and documented checks. Its data does not describe a GateMind camera or participant. | Retain as historical processing evidence. |

All seven cases have source-specific decisions and reasons in the ledger. The clean handoff retains all 16 records. No records were corrected or removed. Synthetic unit-test fixtures are excluded from the quality figures. [Review ledger](week4_review_decisions.json) · [Quality summary](week4_quality_summary.json) · [Clean JSONL](../data/prepared_chunks_clean.jsonl)

## 3. Duplicate and Anomaly Findings

The corpus yielded zero exact-text duplicate groups using SHA-256 of case-sensitive, whitespace-normalised text. The CSV retains its provenance and decision columns with no member rows. The method cannot identify paraphrases, near matches or contradictions between versions. The section context issues in Section 2 were reviewed separately. [Duplicate review](week4_duplicate_review.csv) · [Quality summary](week4_quality_summary.json)

### Separate visual dataset audit

| Dataset or stage | Evidence and limitations |
|---|---|
| CelebA-Spoof delivered metadata, PAD-002E/002F | Official intra-test JSONs contained 494,405 train entries (164,484 live / 329,921 spoof) and 67,170 test entries (19,923 / 47,247). PAD-002E records zero bad paths, missing images and bad labels on both lists, 2,022 train folder/annotation conflicts and three shared ID folders. PAD-002F excluded 216 train rows from those folders, retained the supplied test metadata and derived validation from training ID folders. The working split has 443,101 train, 51,088 validation and 67,170 test manifest rows. These checks concern folder identifiers and cannot establish real-person disjointness. [Visual evidence, PAD-002E, PAD-002E-DIAG and PAD-002F](week4_visual_evidence.json) |
| CelebA-Spoof type and decode coverage | Metadata contain spoof-type codes 1–10 in both official lists, alongside code 0. On the test list the ten nonzero type counts range from 3,530 to 6,477. On train, unresolved labels mean type counts cannot be treated as adjudicated per-attack coverage. PAD-005 scanned 494,189 PAD-004 exported train/validation JPEGs and reports zero missing paths or undecodable/unreadable JPEGs. PAD-003A decoded two test samples in a smoke check. Full raw official-test decode and label quality remain N.V. [Visual evidence, PAD-002E, PAD-003A, PAD-004 and PAD-005](week4_visual_evidence.json) |
| CelebA-Spoof ROI, overlap and remaining conflicts | PAD-004 reports zero train/validation ID-folder overlap. PAD-006 records one train ROI exclusion and 10,780 boxes crossing image edges. PAD-005/PAD-007A document 147 distinct validation matches to exported train JPEGs. The 147 saved exact pairs were cross-checked and had zero label disagreements between their matched files. PAD-007A's adjusted validation has 50,941 records and still contains 166 folder/annotation conflicts. PAD-005 reports 1,916 dHash candidates at Hamming distance ≤3. Of 300 saved candidate examples, 274 remain after exact-pair exclusion. Those are review candidates only. The comparison does not cover all raw-file duplicates or independent tests. [Visual evidence, PAD-004 through PAD-007A-REVIEW](week4_visual_evidence.json) |
| DigiFace-1M P1 | The three manifests were re-counted. 2,000 synthetic identities each have 72 images. Train has 1,800 identities / 129,600 images, validation 100 / 7,200, and synthetic test 100 / 7,200. All three pairwise identity intersections are zero. FR-008B documents validation-only evaluation. Independent real-resident testing and demographic performance remain N.V. [Visual evidence, FR-002 manifests and FR-008B](week4_visual_evidence.json) |
| MEVA activity candidate | The public KF1 release uses publisher-hosted ground-camera video and has an evolving repository of annotations for ActEV activities, including spatiotemporal annotations. Domain fit needs expert review. Door-opening observations may be useful if observable in the intended entrance ROI. The source provides no verified GateMind mapping for dwell, alert thresholds or related consent and split controls. Multi-view overlap can repeat the same event across angles. No GateMind release snapshot, clip manifest, audited labels, agreement results or group split were found in the checked FYP research/AI folders, the local dataset root, or applicable downloaded evidence. Local audit status is N.V. [Visual evidence](week4_visual_evidence.json) · [MEVA publisher and annotation access](https://mevadata.org/) · [NIST ActEV protocols](https://actev.nist.gov/sdl) |

Existing PAD scans and model evidence were read, and saved pairs and DigiFace manifests were checked at coursework audit time. Raw-media decoding and model inference were not repeated for this coursework. Per-image paths, subject identifiers and other restricted visual data stay in the separate local research evidence.

## 4. Representation, Coverage and Bias Assessment

The corpus has 9 current scope chunks, 3 historical pipeline chunks, 2 historical architecture chunks and 2 historical requirements chunks. Topic counts follow the source sections. Face/PAD and activity design each have 2 chunks, requirements traceability and system boundaries each have 2, data governance has 1, and the remaining chunks cover historical evaluation, architecture and lineage. These counts reflect section selection and preparation. [Coverage plot](week4_coverage_by_source.png) · [Coverage tables](week4_quality_summary.json)

| Required area | Evidence needed for adequacy | Presented evidence and gap |
|---|---|---|
| Camera 1 face and permission boundary | Current criteria plus audited attack/identity data and an independent camera protocol | Current design and local research evidence are present. Approved independent target-camera and real-resident tests remain N.V. |
| Camera 2 activity alerts | Observable class criteria, timestamp/ROI agreement, grouped camera/session splits | Scope explains the expectation. No audited local activity taxonomy or split was located. |
| System control | Required decision factors and an actuator command trace under adverse conditions | The scope describes the gates. Hardware and API boundary tests remain N.V. |
| Governance | Versioned rights, retention, consent and applied access records | Current coursework controls are documented. Visual collection and retention need evidence. |

| Bias risk and origin | Source → pipeline decision → prepared data → model/evaluation → potential user effect | Mitigation and later test |
|---|---|---|
| PAD measurement and annotation bias | Folder/annotation discrepancies → ingest annotation labels and leave disagreements flagged → disputed labels in development and validation → PAD training or threshold selection can reward a disputed class boundary → a bona fide visitor could be refused or a presentation attack could pass PAD. [PAD aggregate](week4_visual_evidence.json) | Have authorised reviewers adjudicate conflicts against source evidence. Compare locked-threshold error rates by attack medium and camera, with a clean independent protocol and uncertainty intervals. |
| Synthetic-to-real representation risk | Rendered P1 identities → split by synthetic identity within one dataset → controlled images retain renderer features → classifier performance on subject-disjoint synthetic evaluation may overstate deployment reliability → residents in different illumination or camera conditions may see false accepts or rejects. [P1 aggregate](week4_visual_evidence.json) | Freeze thresholds before use on independent consented real-camera sessions. Report false accepts and rejects by capture condition and supported subgroup where governance and sample sizes permit. |
| Activity scene and source-selection risk | Multi-camera scripted and unscripted candidate video → future mapping of broad event labels to a narrow entrance ROI → possible undercoverage of mundane visits and repeated cross-camera scenes → model may rely on background or evaluation may overstate transfer → benign motion could produce avoidable alerts. [MEVA source](https://mevadata.org/) | Audit labels and time/ROI boundaries with two reviewers, group overlapping views and sessions, and score benign false alerts and per-class coverage on unseen entrances. |

The effects are prospective. Coursework text counts and the local manifest audit cannot establish system-level fairness, robustness or operational safety.

## 5. Privacy, Consent, Rights/Access and Data Governance

| Control | Status | Evidence and responsibility |
|---|---|---|
| Coursework ownership, version and provenance | Verified | The author's coursework sources are allowlisted by file, section, version and SHA-256. The coursework maintainer records version changes. [Source manifest](../data/week3_corpus_manifest.json) |
| Coursework public redistribution | Not Verified | Local use was requested. The author or rightsholder checks permission to publish before a public review or upload. The course handouts were used to establish requirements and are omitted from the corpus and package. |
| CelebA-Spoof ownership and usage terms | Restricted | The publisher restricts use to non-commercial research and restricts copying/publishing/distribution. Access and approved location for this project need documented confirmation. PAD lead and supervisor own that review. [Publisher agreement](https://mmlab.ie.cuhk.edu.hk/projects/CelebA/CelebA_Spoof.html) |
| DigiFace-1M ownership and usage terms | Restricted | Microsoft R-UDA v1.0 limits computational use to non-commercial research and restricts commercial use of results. The Face lead checks allowed research and what may be shared. [Microsoft terms](https://github.com/microsoft/DigiFace1M/blob/main/LICENSE) |
| MEVA publisher access and licence | Verified | Kitware/IARPA describe public release access and CC BY 4.0. Verify the selected release, attribution and ActEV-specific restrictions before applying it to a protocol. [Publisher release notes](https://mevadata.org/resources/README-meva-kf1-data.html) |
| MEVA local version and annotations | Gap | No pinned local project release, access receipt or annotation inventory was located. The activity lead owns release selection and capture-policy relevance. [Visual evidence](week4_visual_evidence.json) |
| Human consent, collection basis and disclosure | Not Verified | Raw face and activity information is sensitive. Publisher availability does not evidence informed consent for a GateMind resident pilot. Before a pilot, a supervisor and research lead must verify approval, consent and disclosure for enrolment, visitors and footage use. |
| Retention, removal and access controls | Gap | The coursework documents its own review ledger. Visual data retention periods, participant removal procedures and enforced research roles require written policies and tests, with a designated research data custodian. |
| Minimisation in this handoff | Verified | Only allowlisted project text and aggregated visual audit values appear in the coursework additions. Export metadata field allowlisting, text screening and manual review cover this scope. The coursework maintainer checks release artefacts before sharing. [Ledger](week4_review_decisions.json) · [Tests](../tests/test_week3_week4_handoff.py) |

## 6. Mitigation Plan and Residual Risk

| Issue | Evidence | Action | Owner and timing | Residual risk |
|---|---|---|---|---|
| Historical or fragmentary text can be cited out of context | A3/A5 notes and flags | Keep historical markers and source offsets. Consult full sections and the current scope when preparing later coursework. | Coursework author, before each reuse | Identical snippets do not guarantee version authority. |
| PAD label ambiguity, exact and near overlap, and ROI anomalies | PAD-002E/002F/004/005/006/007A | Adjudicate conflicting labels, confirm near pairs, split related captures at the source, audit edge crossings and lock the independent protocol before measuring. | PAD research lead, before locked-threshold evaluation | Perceptual hashing misses some related captures. Camera and attack distribution can still shift. |
| P1 domain realism | FR-002/008B | Keep synthetic data as a controlled baseline. Obtain approved independent face verification data and freeze the use case and test operating point. | Face research lead and supervisor, before resident testing | Sparse independent sessions may limit uncertainty estimates and subgroup comparisons. |
| Activity labels and multiview leakage | Publisher metadata and local evidence gap | Pin release, map observable labels, document class and boundary agreement, group all linked clips and report held-out benign false alerts. | Activity lead, before training or evaluation | Candidate scenes and labels may remain unrepresentative of household entrances. |
| Consent, access, use and removal | Governance review | Approve collection, document permissions and retention/removal roles, prove access controls and strip sample-level details from public release. | Supervisor and research data custodian, before collection or external release | Terms, access rights and participant choices can change. |

## 7. Impact on Topic 2 Requirements / Evaluation Criteria

The original Topic 2 criteria use historical access-event classes and provisional targets. They provide traceability for design principles. Reapprove operating denominators and thresholds for the current tracks before interpreting evaluation results. [Historical requirements](week2_requirements.md) · [Historical evaluation criteria](week2_evaluation_criteria.md) · [Current crosswalk](GATEMIND_SCOPE_CURRENT.md#current-requirement-crosswalk)

| Historical requirements | Current impact and verification |
|---|---|
| FR1–FR2, NFR4–NFR5 | Timestamped data, completeness and deterministic replay still matter for Camera 2 output and system logs. Text lineage passes here. Verify actual device/event schema and replay separately. |
| FR3 and NFR2–NFR3 | Rebuild class definitions and held-out protocols for each track. PAD label conflicts and leakage threaten error estimates. P1 identity disjointness cannot validate robustness to real acquisition. Activity class coverage needs audited labels and grouped splits. |
| FR4–FR5, RAI3–RAI4 | Camera 2 needs confidence, timestamp and review routing. Unverified activity labels and weak benign coverage can invalidate uncertainty or false-alert estimates. |
| RAI1 and FR6 | Controlled minimisation and reproducible limited audit exports carry forward. Human consent, approved retention and the media-sharing basis remain open. |
| RAI2 and GM-S1 | Activity has zero intended unlock authority. Planned integration tests should exercise access control with adverse and benign activity messages, independently from the face/PAD/permission checks. Operational compliance remains N.V. |

## 8. Topic 4 Quality Gate Decision

| Evidence scope | Decision | Release condition |
|---|---|---|
| Supplementary document corpus | **GO WITH CONDITIONS** for local coursework handoff | Use the reviewed pair, keep source version and historical tags, and open full sections when interpreting fragments. Confirm redistribution rights before publication. Pair equality and the absence of hard failures are recorded. [Quality summary](week4_quality_summary.json) |
| CelebA-Spoof PAD development | **GO WITH CONDITIONS** for controlled research development. **HOLD** for independent or deployment claims. | Restrict use to approved research. Adjudicate discrepancies and remaining near-duplicate candidates, review ROI anomalies and verify independent test access and procedure. [Visual evidence](week4_visual_evidence.json) |
| DigiFace-1M P1 development | **GO WITH CONDITIONS** for synthetic research development. **HOLD** for resident or deployment claims. | Observe Microsoft research-use terms. Retain synthetic split boundaries and obtain independent, consented real-camera evaluation. [Visual evidence](week4_visual_evidence.json) |
| MEVA / entrance activity | **HOLD** for training or evaluation | Require a pinned release and rights record, scoped label and boundary audit, camera/session separation and suitable held-out entrance coverage. [Visual evidence](week4_visual_evidence.json) |

The wider GateMind data and deployment claim remains **HOLD**. The clean JSONL and PKL are the reviewed document handoff for later coursework including Topic 7 if the course requires them. They contain project text. The saved Colab runs verify the supplementary corpus and all seven Topic 4 deliverables. The Topic 4 run reports 16 reviewed records, seven contextual warnings, zero hard failures and zero exact duplicate groups.
