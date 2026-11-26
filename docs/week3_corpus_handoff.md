# Topic 3 supplementary document corpus handoff

The originally submitted Topic 3 **Pathway F — Time-Series** was a valid path for the lab's alternative-pathway design. Its notebook, prepared CSVs, manifests and historical evidence are preserved. The supplementary **Pathway A — Text** produces a document/evidence corpus to satisfy Topic 4's two-format input contract. It contains authored coursework text. Actual image and video dataset quality needs the separate metadata audits documented in the Topic 4 report. [Historical Topic 3 inventory](week3_data_inventory.md) · [Original notebook](../notebooks/week3_pipeline.ipynb)

## Sources and transformation

| Allowlisted source | Role | Version basis |
|---|---|---|
| [Current GateMind scope](GATEMIND_SCOPE_CURRENT.md) | Track A/B requirements, control boundary, governance and crosswalk | `coursework-scope-freeze-v1` and SHA-256 |
| [Topic 2 requirements](week2_requirements.md) | Grouped splits, uncertainty and equivalent comparisons as historical evaluation guidance | Repository base `bdaf993` and SHA-256 |
| [Topic 2 architecture decisions](week2_architecture_decisions.md) | Historical prototype review and responsibilities | Repository base `bdaf993` and SHA-256 |
| [Topic 3 pipeline decisions](week3_pipeline_decisions.md) | Historical preparation controls and exercise evidence | Repository base `bdaf993` and SHA-256 |

Only listed sections are extracted from project-authored Markdown. Public republication rights are unverified. The lab handouts, third-party datasets, external pages, biometric samples and personal metadata are outside the source allowlist. The manifest records the source paths, SHA-256, heading line, text offsets, section-level topic, version, access status and transformation. Sources are hashed at repository LF line endings, matching the Git text blobs for the historical sources. Export hashes are computed over exact file bytes. [Manifest](../data/week3_corpus_manifest.json) · [Allowlist and builder](../src/coursework_corpus.py)

Both candidates use the same heading boundaries and 500-character budget. On this corpus both produced 16 chunks. Fixed slicing made six cuts within words and seven inside paragraph blocks. Paragraph-aware packing made zero cuts within words and three inside oversized blocks, preferring a line boundary and then a word boundary. The budget is large enough for each current design paragraph and small enough for individual manual review. It keeps all selected source content apart from structural boundary whitespace. List items and rows are preserved as much as possible, with the original section available for continuation context. This method does not use embeddings or semantic similarity. [Chunker comparison by section](../data/week3_corpus_manifest.json) · [Supplementary notebook](../notebooks/week3_corpus_handoff.ipynb)

## Output contract

- `data/prepared_chunks.jsonl` contains `chunk_id`, `text` and `metadata` per line. Prefer it for inspection.
- `data/chunks.pkl` contains a protocol-4 Python list of `types.SimpleNamespace` objects with `page_content` and `metadata`. The metadata includes the same ID. This uses the standard library. Only load these authored coursework PKLs. The notebook verifies the expected digest and uses a type-restricted reader.
- `data/week3_corpus_manifest.json` records the 16 output records, paired hashes and source lineage. The notebook reloads both formats, compares the full records, and rebuilds and compares the logical records and output bytes.

Topic 4 uses the raw pair above as input and writes `data/prepared_chunks_clean.jsonl` and `data/chunks_clean.pkl`. Clean and raw have the same logical records for this review because every historical warning received a Retain decision. [Topic 4 quality summary](week4_quality_summary.json)

## Local run

From the coursework root, use Python 3.10+ and `python -m pip install -r requirements-week4.txt`. Launch both notebooks with a Python 3 Jupyter kernel. Skip the first cell in each notebook because it is the Colab ZIP uploader. Run the supplementary notebook first when regenerating the inputs. Run the Topic 4 notebook next, then `python -m unittest discover -s tests -v`. An optional headless rerun can use Jupyter's notebook execution command if `nbconvert` is installed.

The separate visual evidence snapshot can be rebuilt on the authorised FYP machine with `python -m src.coursework_visual_evidence --fyp-root "PATH_TO_FYP_PRODUCT"` from the coursework root. The notebook uses the tracked aggregate, so other runtimes need no local media or restricted research reports.

## Google Colab

1. Open a fresh Python 3 Colab runtime only after review and when coursework cloud use is approved. Use the completed coursework folder as the working project. The first cell accepts a safe coursework ZIP with the project files at its archive root. If the project is already mounted or extracted, skip that cell and set the project root as shown below. Keep their relative paths. To build from sources you need the four Markdown files above, `src/coursework_corpus.py` and an existing `data/` directory. For Topic 4 also include the full `src/` folder, `requirements-week4.txt`, the prepared pair and manifest, the review ledger, the visual evidence JSON, the formal report, and both notebooks in their repository paths. The simplest approach is to use the complete coursework review folder with its safe files.
2. If using Google Drive, run the following in a temporary setup cell above the notebook's first code cell. Change the path to your actual Drive folder. If using the Colab Files pane, place the folder at `/content/ai-engineering-gatemind-ai` or set the same environment variable to its actual runtime path.

   ```python
   from google.colab import drive
   import os
   drive.mount("/content/drive")
   os.environ["GATEMIND_COURSEWORK_ROOT"] = "/content/drive/MyDrive/ai-engineering-gatemind-ai"
   ```

3. Open `notebooks/week3_corpus_handoff.ipynb` in Colab and run all cells to reproduce the pair if needed. Open `notebooks/week4_quality.ipynb` and run all cells. The setup installs the pinned dependencies when required. If Colab reports a runtime restart after first installation, restart before imports, restore the root setting and run all cells again.
4. Check that the final cell reports 16 approved clean records and checks all seven required files. Compare the raw and clean data hashes and the seven warning rows with the local summary. PNG bytes can vary by platform or fonts. Check the plotted values. Save the real Colab execution outputs for the final audit.

The coursework notebooks preserve the submitted Google Colab outputs. The supplementary run verified 16 paired records and the source manifest. The Topic 4 run checked seven deliverables and verified 16 clean records, seven warnings, zero hard failures and zero exact duplicate groups. The saved data and manifest hashes match the local files.
