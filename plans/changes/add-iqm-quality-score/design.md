## Context

Measured 2026-11-24 with scratch scripts outside the repository, on the MR-ART bundles
(`data/eval/bundles`, MRIQC 0.16.1, 436 scans) and the chunk 0 bundles from MRIQC 24.0.2
(`data/eval/bundles-mriqc24-c00`, 71 scans). AUC is for `pass` against `fail`:

| Evidence | 0.16.1 | 24.0.2 chunk 0 |
|---|---|---|
| Best single IQM | 0.998 | 1.000 |
| Logistic regression, all IQMs, subject-grouped 5-fold | 0.995 | 1.000 |
| Outlier score (robust Mahalanobis, two-sided) | 0.459 | 0.606 |
| Flag count | 0.558 | 0.500 |
| Mean signed robust z, 25 directional IQMs | 0.940 | 0.868 |
| First principal component of the signed z | 0.922 | 0.960 |

Flags are already one-sided (`metric_flags` in `stats.py`); they fail because few scans in a
mostly bad sample reach a robust z of 3.

## Goals / Non-Goals

**Goals:**

- A quality score that needs no labels, that does not depend on most scans being good, and that
  the model receives as evidence.
- A report that shows how much each evidence item, and a supervised baseline, agree with the
  ratings.

**Non-Goals:**

- Community reference data (`add-community-reference`).
- Any training on ratings that feeds a bundle or a prompt. The supervised baseline is for the
  report only.
- Changing flags or the outlier score.

## Decisions

- **Signed robust z per IQM.** z = (value − median) / (1.4826 × MAD) within the scan's
  comparison group (the same group as the project percentiles), multiplied by −1 for
  `lower_worse`. IQMs whose direction is `outside_range` or unknown are left out, and so are
  `summary_*` intensity statistics, whose units depend on the scanner. z is clipped to ±10 so
  one metric cannot dominate.
- **Two combinations, one in the bundle.** The mean signed z (simple, stable in small groups)
  and the first principal component of the signed z values (oriented so most loadings point
  worse). The report measures both. The bundle carries one, chosen by `stats_config`; the
  default is decided in task 3.3 from the full 24.0.2 export.
- **Top contributors.** The metrics with the largest signed z, as for the outlier score, so the
  model can cite them.
- **Score percentile.** The score's percentile within the comparison group, so a reader sees
  where the scan stands.
- **Labels only in the report.** The baseline is a numpy logistic regression with L2 penalty,
  fitted per fold with subjects grouped, so no subject's scans are in both the training and the
  test fold. Its out-of-fold scores appear in the report as one more evidence row.

## Risks / Trade-offs

- [MR-ART is easy for IQMs: one artifact type, large effects] → the report states the dataset;
  conclusions about other artifacts wait for other data.
- [Small comparison groups give unstable MAD and principal components] → use `min_stratum_size`
  as the project percentiles do; record when the score falls back or is missing.
- [Equal weights in the mean treat redundant IQMs (for example the `fwhm_*` family) as several
  votes] → the principal component down-weights redundancy; the report compares both.

## Open Questions

- Which combination is the default (task 3.3)?
- ~~Should `summary_*` statistics enter the score after a per-scan normalisation?~~ No (user,
  2026-11-25): they stay out of the score and are more useful to the rater. They can be added
  later.
