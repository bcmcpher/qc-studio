## ADDED Requirements

### Requirement: Direction-aware quality score

The system SHALL compute, for each scan, a quality score from the robust z-scores of its IQMs
within its comparison group, each signed so that a positive value means worse in the metric's
direction of concern. It SHALL record the method, the score, its percentile and the top
contributing metrics. It SHALL NOT use ratings.

#### Scenario: Mostly bad sample

- **WHEN** a comparison group has 7 scans with high `cjv` and low `snr_total`, and 3 scans with
  low `cjv` and high `snr_total`
- **THEN** the 3 clean scans have the lowest quality scores, although they are the farthest from
  the median

#### Scenario: Metric without a direction

- **WHEN** a metric has direction `outside_range` or is a `summary_*` statistic
- **THEN** it is not used in the score and is not listed in `metrics_used`

#### Scenario: Group too small

- **WHEN** the comparison group has fewer scans than `min_stratum_size`
- **THEN** the bundle has no score and its note gives the reason
