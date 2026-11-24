## Context

`add-local-model-deployment` section 1 built the Nipoppy study at
`/media/data/qc-studio/data/nipoppy` and exported 436 bundles from the MRIQC 0.16.1 group TSV.

MRIQC 24.0.2 runs in the same study, outside this repository (user, 2026-11-23: the repository
tracks only qc-studio code). The run code, its decisions and its results are in the study's
`code/mriqc/README.md`. Facts this change depends on:

- Output: `derivatives/mriqc/24.0.2/output/`, beside the 0.16.1 folder. One IQM JSON per scan
  under `sub-*/anat/`, one HTML report per scan, and 9 verbose-report SVGs per scan under
  `sub-*/figures/`. No brain mask NIfTI is written.
- Chunk 0 (24 subjects, 71 scans, every label × acquisition cell, 8 control subjects) is done.
  Chunks 1–5 run when the user starts them.
- The image reports `24.1.0.dev0+gd5b13cb5.d20240826`. That is the 24.0.2 release commit.
- 24.0.2 IQMs are not interchangeable with 0.16.1 values. Only `efc` agrees within 3%. `fber`
  is −1 on 33 of 71 scans and `qi_1` is 0 on all of them. The motion-sensitive IQMs (`cjv`,
  `cnr`, `snrd_total`, `inu_med`) still track motion.

## Goals / Non-Goals

**Goals:**

- Bundles exported from MRIQC 24.0.2 output, with the version recorded as 24.0.2.
- The existing 0.16.1 bundle build unchanged by default.

**Non-Goals:**

- Running MRIQC, or any analysis code in this repository.
- fMRIPrep, FreeSurfer and template-space views (a later change).
- Re-running the evaluation on the new bundles, or mixing the two MRIQC versions in one
  evaluation.

## Decisions

- **Selectable QC config.** `build.py --qc_json` picks the config; the default stays
  `mrart_qc.json`, so existing commands behave as before.
- **Version 24.0.2, normalized in the bundles** (user, 2026-11-23). The bundle records `24.0.2`
  and also keeps the reported string.
- **The QC config states the version** (user, 2026-11-24). A QC task may set an optional
  `mriqc_version` (here `"24.0.2"`). The export records it as the bundle's `mriqc_version` and
  keeps the JSON's `provenance.version` in a new `mriqc_reported_version` field. Without the key,
  the export behaves as before. This keeps the MR-ART quirk in `mrart_mriqc24_qc.json` rather than
  in a mapping inside the export. It still changes shared code: `QCTask`
  (`ui/models/qc_models.py`), `ProvenanceMetadata` (`ui/evidence_bundle/models.py`) and the
  provenance step in `ui/evidence_bundle/acquisition.py`.
- **Verbose reports** (user, 2026-11-23). The SVG figures may serve as montage images for the
  QC panel and the bundles.
- **One version per evaluation.** Because the IQMs differ, a bundle set and its evaluation use
  one MRIQC version. Thresholds tuned on 0.16.1 do not carry over.

## Risks / Trade-offs

- [No brain mask from MRIQC 24.0.2] → mask overlay views stay absent; record this for the
  fMRIPrep change.
- [Chunk 0 is small] → 71 scans are enough to build and test the export, not for evaluation
  results. Only 1 scan is `fail|acq-standard`.

## Open Questions

- None. The change was renamed from `add-mrart-mriqc` (user, 2026-11-24), since it no longer
  runs MRIQC.
