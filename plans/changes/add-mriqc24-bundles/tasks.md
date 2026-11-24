## 1. MRIQC 24.0.2 derivatives (outside the repository)

- [x] 1.1 MRIQC 24.0.2 installed and run on chunk 0 in the Nipoppy study; see the study's `code/mriqc/README.md`

As built (2026-11-23): the run code, the chunk order and the 0.16.1 comparison moved from this
branch to `/media/data/qc-studio/data/nipoppy/code/mriqc/`. The branch was rebuilt without
them; the old commits are kept in the local ref `backup/40-mrart-mriqc-pre-slim`. On
2026-11-24 the change `add-mrart-mriqc` was renamed `add-mriqc24-bundles`, and its branch
`40-mrart-mriqc` was renamed `40-mriqc24-bundles`.

## 2. Bundles from MRIQC 24.0.2

- [ ] 2.1 Add `sandbox/evaluation/mrart_mriqc24_qc.json` and `build.py --qc_json` (default `mrart_qc.json`)
- [ ] 2.2 Add optional `QCTask.mriqc_version`; the export records it as `mriqc_version` and keeps `provenance.version` as `mriqc_reported_version`; set `"24.0.2"` in `mrart_mriqc24_qc.json`
- [ ] 2.3 Test `--qc_json` and the version alias with a small synthetic fixture; run `run_tests.sh`
- [ ] 2.4 Export chunk 0 bundles to a new folder; check the MRIQC version and per-scan JSON in each bundle; diff against the 0.16.1 bundles
- [ ] 2.5 Check whether MRIQC writes a usable brain mask; if so, set `overlay_mri_image_path`, otherwise record the gap for the fMRIPrep change
- [ ] 2.6 Add the bundle-build steps for either MRIQC version to `sandbox/evaluation/README.md`
