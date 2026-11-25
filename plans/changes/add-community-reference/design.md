## Context

`ui/utils/reference_data.py` downloads `<modality>.parquet` from `REFERENCE_DATA_URL` and
filters it by manufacturer, field strength and voxel size. `stats.py` computes reference
percentiles and flags (2.5th and 97.5th percentiles) when rows match. The address is not
committed. MRIQC also has a public Web API that holds IQMs and some acquisition metadata of
contributed runs.

## Goals / Non-Goals

**Goals:**

- Community IQMs in every bundle whose MRIQC version and acquisition have enough records.
- One quality score against the study and one against the community, so the report can compare
  them.
- A prompt that does not treat "typical for this study" as "good".

**Non-Goals:**

- Community images (the Web API has IQMs only).
- Uploading the study's IQMs to the Web API.

## Decisions

- **Source.** Use `REFERENCE_DATA_URL` if the project provides it. Otherwise
  `fetch_reference.py` pages through the Web API's T1w records and writes the parquet format
  that `reference_data.py` reads. The record count, date and query are recorded beside the
  file.
- **Version match.** Reference rows must have the same MRIQC major version as the bundle. When
  fewer than `min_stratum_size` rows match, the bundle has no reference statistics and says why.
  The rows used are recorded (version filter, count).
- **Same score, second group.** The quality score uses the community median and MAD instead of
  the study's. Both scores are in the bundle.
- **Prompt rule.** Community flags and a high quality score count as concerns. A within-study
  percentile is reported as context. Without community data, the prompt says so, and the
  quality score is the main evidence.

## Risks / Trade-offs

- [Web API records may lack the version or acquisition fields] → task 1.1 checks the fields
  first; records without a version are dropped.
- [Community data mixes sites and protocols] → keep the existing filters (manufacturer, field
  strength, voxel size) and record how many rows remain.
- [The Web API changes or is slow] → cache one dated snapshot; bundles record its date.

## Open Questions

- ~~Does the project have the `REFERENCE_DATA_URL` table?~~ Use the MRIQC Web API (user,
  2026-11-25: it is the same source). Probe on 2026-11-25: `GET /api/v1/T1w` answers, 1,877,275
  T1w records with the IQMs, `provenance.version` and `bids_meta`. The oldest record has only
  `modality` and `subject_id` in `bids_meta`. A `where` filter on `provenance.version` was
  ignored (the total did not change), so task 1.1 must find another way to select by version.
- Is a 24.x community sample large enough after the filters for MR-ART's protocol?
