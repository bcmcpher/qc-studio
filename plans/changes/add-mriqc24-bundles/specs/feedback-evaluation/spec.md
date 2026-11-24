## ADDED Requirements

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

The evaluation runner SHALL refuse to stage bundles into an output folder that holds cells from
another MRIQC version.

#### Scenario: Second version in the same output folder

- **WHEN** `run_eval.py` runs 24.0.2 bundles with an `--out_dir` that holds cells from 0.16.1
  bundles
- **THEN** it exits 2 and names the cell, and no earlier result is replaced
