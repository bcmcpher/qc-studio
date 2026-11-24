## Why

The goal is an AI-generated QA score from derived metrics and views, independent of human
ratings, which are used to test it and later to refine models. The first live check
(`add-local-model-deployment`, 2026-11-24) showed that the bundle's own summaries give the model
almost no signal on MR-ART, while the raw IQMs separate the ratings well:

- The best single IQMs separate `pass` from `fail` with AUC 0.99–1.00 (MRIQC 0.16.1, 436 scans).
- The bundle's robust Mahalanobis outlier score has AUC 0.46 (0.61 on 71 MRIQC 24.0.2 scans).
  It is two-sided: a very clean scan is as unusual as a very bad one. In MR-ART about 70 % of
  scans are `uncertain` or `fail`, so the clean scans are the outliers.
- Flags fire on 0.3 metrics per `fail` scan: a `fail` scan is typical for this sample.
- A score that reads each IQM only in its direction of concern, with no labels, reaches AUC 0.94
  (mean signed robust z, 0.16.1) and 0.96 (first principal component of the signed z values,
  24.0.2 chunk 0).

There is also no measure of how much each evidence item tells about quality, so a model run
cannot be compared with the evidence it was given.

## What Changes

- A label-free quality score in each bundle: each IQM's robust z-score within the scan's
  comparison group, signed so that positive is worse, combined into one score with its
  percentile and its top contributing metrics. The two-sided outlier score stays.
- The score in `PACKAGE.md`, and so in the prompt, beside the outlier score.
- An evidence diagnostic in `report.py`: for each evidence item (within-sample percentiles, flag
  count, outlier score, quality score), its AUC against the human ratings for `pass`/`fail`,
  `pass`/`uncertain` and `uncertain`/`fail`.
- A supervised IQM baseline in `report.py`: a logistic regression on the IQMs with
  subject-grouped cross-validation. It is a yardstick in the report only; it is never sent to a
  model and never written to a bundle.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `evidence-bundle`: a direction-aware quality score beside the outlier score.
- `feedback-evaluation`: the report measures each evidence item and an IQM baseline against the
  ratings.

## Impact

- Edits: `ui/evidence_bundle/stats.py`, `models.py` (schema 0.3.0), the `PACKAGE.md` template,
  `sandbox/evaluation/report.py`, tests, `docs/source/development/evidence_bundle_design.md`,
  `plans/README.md`.
- No new dependency: the score and the baseline use numpy only.
- Data: bundles are re-exported outside the repository; nothing is committed.
- Feeds `add-community-reference` (the same score against community IQMs) and
  `add-mosaic-views` (the score selects reference scans).
