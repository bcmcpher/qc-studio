## 1. MRIQC 24.0.2 derivatives (outside the repository)

- [x] 1.1 MRIQC 24.0.2 installed and run on chunk 0 in the Nipoppy study; see the study's `code/mriqc/README.md`

As built (2026-11-23): the run code, the chunk order and the 0.16.1 comparison moved from this
branch to `/media/data/qc-studio/data/nipoppy/code/mriqc/`. The branch was rebuilt without
them; the old commits are kept in the local ref `backup/40-mrart-mriqc-pre-slim`. On
2026-11-24 the change `add-mrart-mriqc` was renamed `add-mriqc24-bundles`, and its branch
`40-mrart-mriqc` was renamed `40-mriqc24-bundles`.

## 2. Bundles from MRIQC 24.0.2

- [x] 2.1 Add `sandbox/evaluation/mrart_mriqc24_qc.json` and `build.py --qc_json` (default `mrart_qc.json`)
- [x] 2.2 Add optional `QCTask.mriqc_version`; the export records it as `mriqc_version` and keeps `provenance.version` as `mriqc_reported_version`; set `"24.0.2"` in `mrart_mriqc24_qc.json`
- [x] 2.3 Test `--qc_json` and the version alias with a small synthetic fixture; run `run_tests.sh`
- [x] 2.4 Export chunk 0 bundles to a new folder; check the MRIQC version and per-scan JSON in each bundle; diff against the 0.16.1 bundles
- [x] 2.5 Check whether MRIQC writes a usable brain mask; if so, set `overlay_mri_image_path`, otherwise record the gap for the fMRIPrep change
- [x] 2.6 Add the bundle-build steps for either MRIQC version to `sandbox/evaluation/README.md`

As built (section 2, 2026-11-24):

- 2.1: `mrart_mriqc24_qc.json` is `mrart_qc.json` with `iqm_path` set to
  `derivatives/mriqc/24.0.2/output/group_T1w.tsv` and `mriqc_version` set. `build.py --qc_json`
  takes a path, or a bare file name that it looks up beside `build.py`. A missing file exits 2.
- 2.2: `QCTask.mriqc_version` (optional, `ui/models/qc_models.py`) goes through
  `parse_qc_config` to `extract_acquisition(..., mriqc_version=)`. `ProvenanceMetadata` gains
  `mriqc_reported_version`, which is set only when the QC task states a version. `PACKAGE.md`
  lists the new field with the other provenance fields. `SCHEMA_VERSION` stays 0.1.0, because the
  field is optional.
- 2.3: 5 new tests (config parse, acquisition, export end to end, `build.py --qc_json`, and the two
  MR-ART configs differing only in `iqm_path` and `mriqc_version`). Full suite: 874 passed.
- 2.4: `build.py --data_dir /media/data/qc-studio/data/nipoppy --sample
  data/eval/sample-mriqc24-c00/sample.tsv --out_dir data/eval/bundles-mriqc24-c00 --qc_json
  mrart_mriqc24_qc.json` (the sample is the 71 chunk 0 rows of `sample/sample.tsv`). 71 of 71
  bundles `ok` in 61 s. Every bundle records `mriqc_version` 24.0.2, the reported string and an
  `md5sum`.
  - Against the 0.16.1 bundles of the same 71 scans: the 0.16.1 bundles have no MRIQC version and
    no `md5sum`, since there is no per-scan JSON. The 24.0.2 bundles fill 7 protocol-signature
    fields (`Manufacturer`, `MagneticFieldStrength`, `EchoTime`, `RepetitionTime`,
    `InversionTime`, `FlipAngle`, `MRAcquisitionType`) from `bids_meta`; in 0.16.1 they were empty.
  - Project statistics use 73 other scans (chunk 0 plus the 3 sub-000103 scans), not 435.
    Percentiles and outlier scores are therefore not comparable with the 0.16.1 bundles until
    all chunks have run.
  - Project-outlier flags: 13 in 24.0.2 against 12 in 0.16.1, on different metrics. Targeted
    noise views: 0 in 24.0.2 against 6 in 0.16.1.
  - `fber` = −1 (MRIQC's value for a zero background) is treated as a value. It is the top outlier
    contributor in 28 of 71 bundles. This is an export issue outside this change; see the README
    known limits.
- 2.5: the 24.0.2 output holds no NIfTI file; the brain mask exists only as the
  `desc-brainmask` SVG. `overlay_mri_image_path` stays unset. The fMRIPrep change must supply the
  mask. The 9 verbose-report SVGs could serve as `montage_path` images; that is not part of this
  change.
- 2.6: `sandbox/evaluation/README.md` step 5 describes `--qc_json` and the version field, and the
  known limits list the 24.0.2 background IQMs and the missing mask.
