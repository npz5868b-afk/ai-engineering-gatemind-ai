# GateMind AI current coursework scope

GateMind AI is a reliability-aware smart access system with secure facial authentication and entrance activity intelligence. This scope freeze applies to Topic 4 and subsequent coursework planning. The Topic 1 and Topic 2 files document the earlier multimodal event-fusion proposal and remain the record for those submissions. The current scope follows the project owner's Topic 4 brief.

## Secure facial authentication

Camera 1 faces the lock user. The secure authentication track assesses face quality, verifies identity, and evaluates presentation attack detection (PAD). The access controller checks permission independently. Face-based unlocking requires a successful identity check, successful PAD and valid permission. A missing or failed mandatory check cannot authorize a face-based unlock. The PIN keypad provides a separate backup path.

The research evaluation requires subject-disjoint development splits, controlled camera and lighting variation, audited bona fide and attack annotations, and held-out verification at a frozen operating point. Record false accepts and rejects for identity verification, and bona fide and attack error rates for PAD. Independent evidence under the intended camera conditions remains a research requirement.

## Entrance activity intelligence

Camera 2 observes a defined entrance zone. The activity track detects people, tracks them through the entrance region of interest (ROI), and classifies temporal activity using audited labels. The interface exposes the predicted activity, confidence, timestamp and reviewable alert. Activity predictions have no physical unlock authority.

The evaluation needs observable class definitions, reviewed time boundaries, footage grouped by source session and camera to control leakage, and held-out entrance-like scenes. Report per-class errors, benign false-alert rates and performance under low visibility or occlusion. Route ambiguous observations to review without inferring criminal intent.

## System boundaries

The planned system includes an ESP32 controller, PIN keypad, electronic or magnetic lock, PIR and door-contact inputs where available, a local inference computer, a FastAPI backend, a homeowner application and an admin dashboard. The integration and operating targets require separate evidence. Fingerprint, RFID/NFC, whole-house CCTV, automatic criminal-intent determination, activity-driven unlocking and automatic physical door movement are excluded from the frozen coursework baseline.

Face recognition and PAD, together with temporal entrance activity recognition, are the two principal AI research areas. Fixed rules and XGBoost may be comparisons under equivalent held-out conditions. Their historical use does not establish readiness for the current tracks.

## Data governance and review

Keep device events and user-visible alerts minimal. Restrict access to biometric or video research data, and record provenance, consent or collection basis, permitted use, retention and removal ownership. Keep raw faces, video, embeddings, credential data and restricted sample metadata outside the coursework repository. Verify the permission and consent basis for the approved capture and evaluation setting before enrolling or recording participants.

## Current requirement crosswalk

**GM-A1** covers face quality, identity, PAD and separate permission evidence for Camera 1. **GM-B1** covers audited temporal classes, grouped data splits and timestamped predictions for Camera 2. **GM-S1** separates activity outputs from lock commands. **GM-G1** covers data minimisation, versioned evidence and restricted access. These are current-scope identifiers for Topic 4 traceability.

Historical FR1/FR2 and NFR4/NFR5 remain useful as principles for timestamped, versioned and reproducible data. Historical FR3 and NFR2 motivate held-out, per-class evaluation with a new label taxonomy. FR4/FR5 and RAI3/RAI4 inform alert review and uncertainty. RAI1 informs minimisation, and RAI2 informs the activity-to-actuator separation. Week 2's event classes and numeric targets remain provisional historical planning values and require a separate review before reuse.
