## 1. Quality score

- [ ] 1.1 Tests with synthetic groups: in a group where most scans are bad, the clean scan scores best and the worst scan scores worst; a `lower_worse` metric counts when low; `outside_range` and `summary_*` metrics are left out; z is clipped
- [ ] 1.2 `stats.py`: signed robust z, mean and first-principal-component combinations, percentile and top contributors; `stats_config` names the combination
- [ ] 1.3 `models.py`: a `quality_score` block (method, score, percentile, metrics used, top contributors, note); schema 0.3.0; old bundles still load
- [ ] 1.4 `PACKAGE.md` template: the score beside the outlier score; test the rendered text
- [ ] 1.5 `run_tests.sh`; commit

## 2. Evidence diagnostic and IQM baseline

- [ ] 2.1 Tests: AUC on a synthetic results table with known separation; a constant evidence item gives 0.5; subject grouping keeps a subject in one fold
- [ ] 2.2 `report.py`: an "Evidence against ratings" table with AUC for `pass`/`fail`, `pass`/`uncertain` and `uncertain`/`fail`, and the sample sizes
- [ ] 2.3 `report.py`: the supervised logistic regression baseline with subject-grouped folds and a fixed seed, as one more row
- [ ] 2.4 `run_tests.sh`; commit

## 3. Run on the MR-ART bundles

- [ ] 3.1 Re-export the 0.16.1 bundles and the 24.0.2 chunk 0 bundles (outside the repository)
- [ ] 3.2 Run the diagnostic on both; record the table in this file
- [ ] 3.3 Choose the default combination; record it in the design

## 4. Close

- [ ] 4.1 `evidence_bundle_design.md`: the quality score and its difference from the outlier score
- [ ] 4.2 `plans/README.md`; `/code-review`
