## ADDED Requirements

### Requirement: Evidence against ratings

The report SHALL give, for each evidence item in the bundles (within-sample percentiles, flag
count, outlier score, quality score), its AUC against the ratings for `pass`/`fail`,
`pass`/`uncertain` and `uncertain`/`fail`, with the number of scans in each comparison.

#### Scenario: Uninformative item

- **WHEN** an evidence item has the same value for every scan
- **THEN** its AUC is 0.5

### Requirement: Supervised IQM baseline

The report SHALL include a supervised classifier on the IQMs, cross-validated with all scans of
a subject in one fold, as a comparison for the models. Its predictions SHALL NOT be written to a
bundle or sent to a model.

#### Scenario: Subject grouping

- **WHEN** a subject has three scans
- **THEN** all three are in the same test fold

#### Scenario: Not a model input

- **WHEN** the baseline has run
- **THEN** no bundle, `PACKAGE.md` or prompt contains its output
