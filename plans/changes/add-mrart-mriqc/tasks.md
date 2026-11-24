## 1. MRIQC 24.0.2 derivatives (outside the repository)

- [x] 1.1 MRIQC 24.0.2 installed and run on chunk 0 in the Nipoppy study; see the study's `code/mriqc/README.md`

As built (2026-11-23): the run code, the chunk order and the 0.16.1 comparison moved from this
branch to `/media/data/qc-studio/data/nipoppy/code/mriqc/`. The branch was rebuilt without
them; the old commits are kept in the local ref `backup/40-mrart-mriqc-pre-slim`.

## 2. Bundles from MRIQC 24.0.2

- [ ] 2.1 Add `sandbox/evaluation/mrart_mriqc24_qc.json` and `build.py --qc_json` (default `mrart_qc.json`)
- [ ] 2.2 Record MRIQC version `24.0.2` for the reported string `24.1.0.dev0+gd5b13cb5.d20240826`, keeping the raw string
- [ ] 2.3 Test `--qc_json` and the version alias with a small synthetic fixture; run `run_tests.sh`
- [ ] 2.4 Export chunk 0 bundles to a new folder; check the MRIQC version and per-scan JSON in each bundle; diff against the 0.16.1 bundles
- [ ] 2.5 Check whether MRIQC writes a usable brain mask; if so, set `overlay_mri_image_path`, otherwise record the gap for the fMRIPrep change
- [ ] 2.6 Add the bundle-build steps for either MRIQC version to `sandbox/evaluation/README.md`
