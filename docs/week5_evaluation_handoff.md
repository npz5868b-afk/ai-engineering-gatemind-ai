# Topic 5 measured external PAD handoff

Part B completed three models on the same ten private external inputs. The public review contains anonymous labels, predictions, spoof scores, correctness, latency and failures in the [CSV](../evaluation/week5_evaluation_results.csv), with [summary](../evaluation/week5_evaluation_summary.json), [qualification](week5_external_data_qualification.md) and [specification](../evaluation/week5_private_eval.json).

## Reproduction

Use Python 3.14 and the versions recorded in `requirements-week5.txt`. Keep the private cohort, original research source and checkpoint payloads outside this repository. The private cohort contains `selection.json`, original `media/`, ten derived `images/`, `lineage.json`, `samples.csv`, `approval.json`, `overlap_review.json` and `cohort.lock.json`. The custodian can supply these locally for authorised reproduction. No media credentials are required for the public preview.

The runner checks checkpoint, source and foundation hashes and validates the sealed media and label roster. The public-preview authorisation route uses verified source licensing and the closed overlap audit. It records missing consent and pretraining identity evidence as residual limits. The original consented-capture approval route remains available. Do not assert consent that has not been verified.

```powershell
python src/week5_pad_eval.py evaluate --cohort "<qualified private folder>" --fyp-root "<FYP root>" --weights "<FS-VFM weights folder>" --output-dir "<private new run folder>"
python src/week5_pad_figures.py --mini-summary "<private new run folder>/week5_evaluation_summary.json" --output "<private new run folder>/mini_evaluation.png"
python -m unittest discover -s tests -v
```

The runner uses fixed binary argmax, CPU FP32, four threads, batch one and no threshold fitting. It applies each checkpoint's existing preprocessing after a 448-pixel maximum-size reduction. PAD008 uses the reviewed face ROI and full frame. FS-VFM uses full frame. Median latency covers one successful model forward after decode and preprocessing. First forwards are included with no warm-up discarded. Hardware speed and cold-start variation affect latency on reproduction.

The notebook verifies the saved genuine inference receipt and recomputes summary metrics from the CSV. It retains actual local Jupyter outputs. Its verification execution is distinct from the preceding private model run. The chart builder reproduces the five exported figures directly from the recorded summary.

## Gate and review

All thirty model/input pairs completed with zero technical failures. All three candidates exceeded the proposed BPCER limit. Partial FS-VFM has the lowest observed ACER and is the provisional next investigation candidate. Integration remains HOLD. Coursework results and report passed independent final review, with source, consent, small-sample and identity-overlap limits disclosed. No Colab inference execution is claimed. GitHub publication is authorised following the final review.

## Figure verification and final report

Run `python src/week5_verify_figures.py` to rerun the existing figure-generation function and verify its values against the measured CSV. The command writes all input/output hashes to `evaluation/week5_figure_execution.json`. The editable DOCX is the final academic report source, and its PDF was exported using Microsoft Word. See [submission checklist](week5_submission_checklist.md).
