## Why

Bundles compare each scan with its own study only. That comparison says what is typical for the
study, not what is good: in a study where most scans are bad, a bad scan looks normal. MRIQC
publishes IQMs from scans contributed by the community. The bundle already has a slot for a
reference comparison (`reference`, `reference_percentile`), loaded from `<modality>.parquet`
at `REFERENCE_DATA_URL`, but that address is not in the repository, so every MR-ART bundle says
"no t1w reference data". The prompt also treats a metric typical for the study as fine.

## What Changes

- A source for community T1w IQMs: the parquet at `REFERENCE_DATA_URL` if the project provides
  it, or else a script that downloads T1w records from the MRIQC Web API into the same parquet
  format, cached outside the repository.
- Community records filtered to the bundle's MRIQC major version, since IQMs differ between
  MRIQC versions (0.16.1 against 24.0.2: only `efc` agrees within 3 %).
- Community percentiles and flags in each bundle, beside the within-study ones.
- The quality score of `add-iqm-quality-score` computed a second time against the community
  records.
- A prompt rule: a metric is a concern when it is outside the community range in its direction
  of concern, or when it drives a high quality score. A within-study percentile alone is context.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `evidence-bundle`: community reference statistics, version-matched, and a quality score
  against them.
- `model-feedback`: the prompt reads community and within-study evidence differently.

## Impact

- Edits: `ui/utils/reference_data.py`, `ui/evidence_bundle/stats.py`, `models.py`, the
  `PACKAGE.md` template, `sandbox/model_adapters/prompt.md`, tests, `plans/README.md`.
- New file, if the Web API route is used: a fetch script under `sandbox/evaluation/`.
- Data: the community table is cached outside the repository and never committed.
- A changed prompt changes every prompt hash, so earlier evaluation cells are resent.
- Depends on `add-iqm-quality-score`.
