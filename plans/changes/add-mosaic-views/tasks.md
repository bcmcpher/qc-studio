## 1. Mosaic and view size

- [ ] 1.1 Tests: the mosaic is byte-identical on two renders; slices are evenly spaced within the bounding box; anisotropic input keeps its aspect ratio
- [ ] 1.2 `render.py` and `view_rules.py`: the mosaic view; an export setting for view pixel size
- [ ] 1.3 Measure Qwen tokens for the core views and the mosaic at three sizes; add the table to `SERVING.md`
- [ ] 1.4 Choose the default size and slice count; record them in the design
- [ ] 1.5 `run_tests.sh`; commit

## 2. Reference views

- [ ] 2.1 Tests: the reference has the same protocol signature and another subject; `best` takes the lowest quality score; `typical_good` takes the median of the best-scored quarter; no ratings are read
- [ ] 2.2 `export.py`: choose the reference after the scores are computed; render its views; record `bids_name`, score and method in the bundle
- [ ] 2.3 `PACKAGE.md` template: label the reference views; test
- [ ] 2.4 `run_tests.sh`; commit

## 3. Images-only prompt and view sets

- [ ] 3.1 Tests: the images-only prompt has no metric, outlier or score section
- [ ] 3.2 `base.py` and `prompt.md`: the images-only variant
- [ ] 3.3 `run_eval.py`: view sets `images_only`, `core_mosaic`, `core_mosaic_ref_best`, `core_mosaic_ref_typical`; dry run gives image tokens per model
- [ ] 3.4 `run_tests.sh`; commit

## 4. Full evaluation (moved from `add-local-model-deployment` section 5)

- [ ] 4.1 Export the MRIQC 24.0.2 bundles for all 436 scans with the new views to `data/eval/bundles-mriqc24`
- [ ] 4.2 `run_eval.py --dry_run`; record request count and token estimate
- [ ] 4.3 Run with Qwen in tmux session `qc-studio-eval`, log `logs/eval.log`
- [ ] 4.4 `report.py --seed 20261119` outside the repository; record the main results here

## 5. Close

- [ ] 5.1 `evidence_bundle_design.md`: mosaic and reference views
- [ ] 5.2 `plans/README.md`; `/code-review`
