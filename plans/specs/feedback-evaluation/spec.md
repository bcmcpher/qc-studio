# feedback-evaluation Specification

## Purpose
Evaluate model feedback on labelled evidence bundles: export bundles for a labelled sample, run
each model over view variants, and report validity and agreement with the labels. The
requirements of `add-feedback-evaluation` join this file when that change is archived.

## Requirements

### Requirement: Selectable pipeline output

The bundle build SHALL take a QC config option, so bundles can be exported from any MRIQC
version in the study. Without the option it SHALL use the 0.16.1 config.

#### Scenario: Bundles from MRIQC 24.0.2

- **WHEN** `build.py --qc_json mrart_mriqc24_qc.json` runs
- **THEN** each bundle reads its IQMs from `derivatives/mriqc/24.0.2/output/` and records MRIQC
  version `24.0.2`

#### Scenario: Default unchanged

- **WHEN** `build.py` runs without `--qc_json`
- **THEN** the bundles are the same as before this change except `schema_version`: IQMs from
  the 0.16.1 group TSV, and no MRIQC version, because 0.16.1 shipped no per-scan JSON

#### Scenario: Reported version kept

- **WHEN** `mrart_mriqc24_qc.json` is used and a scan JSON reports version
  `24.1.0.dev0+gd5b13cb5.d20240826`
- **THEN** the bundle records `24.0.2` and also keeps the reported string

### Requirement: One MRIQC version per evaluation

The evaluation runner SHALL refuse to stage bundles from more than one MRIQC version, or into an
output folder that holds cells from another MRIQC version. It SHALL refuse to collect cells from
more than one MRIQC version. The results TSV SHALL record each row's MRIQC version.

#### Scenario: Second version in the same output folder

- **WHEN** `run_eval.py` runs 24.0.2 bundles with an `--out_dir` that holds cells from 0.16.1
  bundles, at any path and for any model
- **THEN** it exits 2 and names the cell, and no earlier result is replaced

#### Scenario: Two versions in the bundle folder

- **WHEN** the bundle folder holds bundles from 0.16.1 and from 24.0.2
- **THEN** it exits 2 and names one bundle of each version

#### Scenario: Cell without a recorded version

- **WHEN** a `cell.json` was written before the version was recorded
- **THEN** that cell is not checked, and the run can resume

#### Scenario: Collect a mixed folder

- **WHEN** `run_eval.py --collect_only` runs on an output folder with cells from two MRIQC
  versions
- **THEN** it exits 2 and writes no results table

#### Scenario: Version in the results

- **WHEN** the results TSV is written
- **THEN** each row has an `mriqc_version` column, empty for bundles without a version

### Requirement: Resend on a changed reply limit

The evaluation runner SHALL treat the adapter's effective reply token limit and its generation
settings as part of what a cell sends. A changed setting SHALL be sent into new cells, so that
no cell holds replies from two configurations. The results TSV and the report SHALL show each
cell's reply limit.

#### Scenario: Adapter default limit raised

- **WHEN** a run without `--max_tokens` has finished, the adapter's default reply limit is raised,
  and `run_eval.py` runs again with the same options
- **THEN** the replies are sent again into new cells, and the results show the old and new cells
  with their own reply limits

#### Scenario: Setting changed for part of the bundles

- **WHEN** a run has finished, a generation setting of the adapter changes, and `run_eval.py` runs
  again on a subset of the bundles
- **THEN** the new replies go into new cells, and the earlier cells keep all their replies

#### Scenario: Same request with and without images enabled

- **WHEN** an `iqms` cell from a full run exists and `run_eval.py` runs again with `--iqms_only`
- **THEN** the cell is kept, because the request is the same

### Requirement: No partial download kept

The download script SHALL remove a partial file when a download fails for any reason, and SHALL
record in its manifest only files whose size matches the listed size.

#### Scenario: Read error during a download

- **WHEN** the connection fails or ends early while a file is downloading
- **THEN** no `.part` file remains, the file is not recorded in `download.json`, and the other
  files are still downloaded

#### Scenario: Old file of the wrong size

- **WHEN** a local file exists with a size that differs from the listed size
- **THEN** `download.json` does not record it, even if an earlier `download.json` did
