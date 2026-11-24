## Why

The MR-ART bundles carry little pipeline evidence. The Nipoppy study had only the MRIQC 0.16.1
`group_T1w.tsv` that ships with the dataset: no per-scan IQM JSON, no report and no mask. The
export reads per-scan MRIQC JSONs beside the group TSV and records the MRIQC version, so bundles
built from a current MRIQC run give the model and the evaluation richer, versioned input.

MRIQC 24.0.2 now runs in the study, outside this repository. Its code, run notes and the
comparison with 0.16.1 are in the study's `code/mriqc/README.md`
(`/media/data/qc-studio/data/nipoppy/code/mriqc/`). This change covers only the qc-studio side:
building bundles from that output.

## What Changes

- `sandbox/evaluation/mrart_mriqc24_qc.json`: a QC config that reads
  `derivatives/mriqc/24.0.2/output/`.
- `build.py --qc_json`: pick the QC config; the default stays `mrart_qc.json`.
- The bundles record MRIQC version `24.0.2` for the image's reported string
  `24.1.0.dev0+gd5b13cb5.d20240826`, and keep the raw string.
- README steps for building bundles from either MRIQC version.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `feedback-evaluation`: the bundle build takes a selectable QC config, so bundles can come from
  either MRIQC version.

## Impact

- New files: `mrart_mriqc24_qc.json`, a test, this change.
- Edits: `sandbox/evaluation/build.py` (`--qc_json`), `sandbox/evaluation/README.md`,
  `plans/README.md` (change table). The version alias may touch `ui/evidence_bundle/` (see
  design.md).
- Data: bundles are written under `/media/data/qc-studio/data/eval/`, outside the repository.
  The 0.16.1 baseline and the existing bundles stay as they are.
- Out of scope: running MRIQC (study `code/mriqc/`), fMRIPrep and FreeSurfer.
