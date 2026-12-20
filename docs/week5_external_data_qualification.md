# Topic 5 external preview qualification

**GO WITH CONDITIONS for local noncommercial coursework comparison.** Ten AxonData public-preview files were qualified and scored. Raw media, decoded frames, face coordinates, source filenames and consent-status records are kept in private local storage. No subject identity inference was performed.

## Source and rights

AxonData's pinned public preview declares CC BY-NC 4.0. It permits the limited noncommercial reproduction and frame extraction used here, subject to applicable rights. Attribution is retained through the publisher URL, revision and licence. Copyright permission and this coursework owner's execution authorisation are documented. Individual consent forms and a person-level roster were not supplied, so their status remains Not Verified. This limited local PAD use does not establish permission for commercial deployment or publication of the media. [Publisher](https://huggingface.co/datasets/AxonData/face-anti-spoofing-dataset/tree/89d658fffa10ee93cc3010e53741d435fbadd3f6) · [Licence](https://creativecommons.org/licenses/by-nc/4.0/)

The alternative UniDataPro preview declares CC BY-NC-ND 4.0, with 32 videos covering two people and one genuine recording per person. Its source card documents studio capture and scenario metadata. The primary supplied the requested 4/3/3 coverage, so no alternative media were acquired. No conclusion that the ND licence forbids all private technical processing was made. [Alternative](https://huggingface.co/datasets/UniDataPro/asian-face-presentation-attack-detection/tree/992217da38d3872aaaf3b126a60fd72ae7bdedba)

## Labels and selection

Four numerically first Selfies records and three lexicographically first videos from each of Replay_mobile_attacks and Replay_display_attacks/Screen were fixed before inference. The publisher describes those categories as genuine, phone replay and monitor/laptop replay. Ground truth follows that folder taxonomy. Visual decode review established readable real imagery and usable face annotations. Publisher labels are the reference truth and were not independently capture-witnessed. Ten separate files may include related sources or sessions.

Exactly ten source files, totalling 286,572,233 bytes, were downloaded individually. Four original stills were decoded upright. For each of six videos, FFmpeg extracted the first decoded frame at or after 50% of stream duration. No frame was selected using PAD output. Original source hashes, extracted-frame hashes, timestamps and face boxes remain in the private lineage. Haar proposals were reviewed and four missing or misplaced face boxes corrected before sealing. No synthetic media were created.

## Development overlap and reservation

Source bytes and dimension-prefixed RGB pixel SHA-256 were compared against all 494,189 available raw development fingerprints and the same number of converted fingerprints. Chunk hashes were verified against their completion inventories. There were zero exact matches and six dHash candidate pairs at Hamming distance at most five. The candidates represented three development images in raw and converted views. Full-frame review found different scene and media content, so all were closed as perceptual-hash collisions. Zero unresolved candidates remained before scoring.

The documented candidate training and tuning paths use CelebA-Spoof and the pinned VGGFace2 FS-VFM foundation. These selected Axon files were newly acquired for coursework and absent from the known development fingerprint inventory. Complete VGGFace2 and ImageNet rosters are unavailable. Image transformation, subject and source-session overlap can therefore remain undetected. Identity independence is Not Verified. No formal FYP reserved inputs were consumed. [Machine-readable evidence](../evaluation/week5_external_qualification.json)

## Retention and interpretation

Keep the private media accessible to the coursework owner and local evaluator only and remove it when the marking and review need ends under the owner's retention decision. Release only anonymous scores and aggregate plots for review. The 4/3/3 cohort supports descriptive frame-level comparison. It leaves print, masks, temporal PAD, demographic fairness, independent subjects, target-camera reliability and system latency unverified. Model acceptance remains HOLD because every candidate's measured BPCER exceeded 10%.
