## ADDED Requirements

### Requirement: Version-matched community reference

The system SHALL compare a scan's IQMs with community MRIQC records only when the records have
the same MRIQC major version as the scan. The bundle SHALL record the version filter and the
number of rows used.

#### Scenario: Other MRIQC version

- **WHEN** a bundle is from MRIQC 24.0.2 and the community table holds 0.16.1 and 24.x rows
- **THEN** only the 24.x rows are used

#### Scenario: Too few rows

- **WHEN** fewer than `min_stratum_size` community rows match the scan
- **THEN** the bundle has no reference percentiles, and its reference note gives the reason

### Requirement: Quality score against the community

When community reference rows are used, the system SHALL also compute the direction-aware
quality score against those rows, and SHALL keep the score against the study.

#### Scenario: Both scores

- **WHEN** a bundle has community reference rows
- **THEN** it has a quality score against the study and one against the community, each with
  its method and group size
