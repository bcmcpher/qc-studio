## ADDED Requirements

### Requirement: Resend on a changed reply limit

The evaluation runner SHALL treat the adapter's effective reply token limit and its settings as
part of what a cell sends. A cell whose stored settings differ from the current ones SHALL be
resent.

#### Scenario: Adapter default limit raised

- **WHEN** a run without `--max_tokens` has finished, the adapter's default reply limit is raised,
  and `run_eval.py` runs again with the same options
- **THEN** the replies are sent again into new cells, and the old replies are not reported as the
  current results

### Requirement: One MRIQC version per output folder

The evaluation runner SHALL refuse to run or collect when the output folder holds cells from
more than one MRIQC version, or from a version other than the bundles' version, at any path.

#### Scenario: Cell of another version at another path

- **WHEN** `--out_dir` holds a cell from MRIQC 0.16.1 at a path that no 24.0.2 bundle maps to,
  and `run_eval.py` runs 24.0.2 bundles
- **THEN** it exits 2 and names the cell

#### Scenario: Collect a mixed folder

- **WHEN** `run_eval.py --collect_only` runs on an output folder with cells from two MRIQC
  versions
- **THEN** it exits 2 and writes no results table

### Requirement: No partial download kept

The download script SHALL remove a partial file when a download fails for any reason, and SHALL
record in its manifest only files whose size matches the listed size.

#### Scenario: Read error during a download

- **WHEN** the connection fails while a file is downloading
- **THEN** no `.part` file remains, and the file is not recorded in `download.json`

#### Scenario: Old file of the wrong size

- **WHEN** a local file exists with a size that differs from the listed size
- **THEN** `download.json` does not record it under the listed size
