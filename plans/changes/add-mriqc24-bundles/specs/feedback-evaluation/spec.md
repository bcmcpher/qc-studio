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
- **THEN** the bundles are the same as before this change: IQMs from the 0.16.1 group TSV, and
  no MRIQC version, because 0.16.1 shipped no per-scan JSON

#### Scenario: Reported version kept

- **WHEN** `mrart_mriqc24_qc.json` is used and a scan JSON reports version
  `24.1.0.dev0+gd5b13cb5.d20240826`
- **THEN** the bundle records `24.0.2` and also keeps the reported string
