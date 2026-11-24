## ADDED Requirements

### Requirement: Stated MRIQC version

A QC task MAY state the MRIQC version of its IQM source. When it does, the bundle SHALL record
that version as its MRIQC version and SHALL keep the version reported in the MRIQC JSON as a
separate field.

#### Scenario: Version stated in the QC task

- **WHEN** a QC task sets `mriqc_version` to `24.0.2` and the scan JSON reports
  `24.1.0.dev0+gd5b13cb5.d20240826`
- **THEN** the bundle's `mriqc_version` is `24.0.2` and its `mriqc_reported_version` is
  `24.1.0.dev0+gd5b13cb5.d20240826`

#### Scenario: Version not stated

- **WHEN** a QC task has no `mriqc_version`
- **THEN** the bundle's `mriqc_version` is the version reported in the MRIQC JSON, as before, and
  the bundle has no `mriqc_reported_version` field

#### Scenario: Stated version not confirmed

- **WHEN** a QC task states `mriqc_version` and the MRIQC JSON reports no version, or another
  major version
- **THEN** the bundle records the stated version, and the export summary notes the mismatch
