## 1. Community data source

- [ ] 1.1 Decide the source with the user: `REFERENCE_DATA_URL`, or the MRIQC Web API. For the Web API, check which fields the T1w records hold (IQMs, MRIQC version, manufacturer, field strength, voxel size)
- [ ] 1.2 If the Web API: test and write `fetch_reference.py` (paged download, parquet in the `reference_data.py` format, a JSON beside it with date, query and count); data outside the repository
- [ ] 1.3 Fetch a snapshot; record the record count per MRIQC major version

## 2. Version-matched reference statistics

- [ ] 2.1 Tests: rows of another MRIQC major version are not used; too few rows gives no reference statistics and a note
- [ ] 2.2 `reference_data.py` and `stats.py`: the version filter; the bundle records the filter and row count
- [ ] 2.3 `stats.py`: the quality score against the reference rows; tests; schema minor version
- [ ] 2.4 `run_tests.sh`; commit

## 3. Prompt rule

- [ ] 3.1 `PACKAGE.md` template: community percentiles and flags beside the within-study ones; the two quality scores
- [ ] 3.2 `prompt.md`: community flags and the quality score are concerns; a within-study percentile is context; the case without community data
- [ ] 3.3 Tests on the rendered prompt; `run_tests.sh`; commit

## 4. Run and close

- [ ] 4.1 Re-export the 24.0.2 bundles with the reference; run the evidence diagnostic of `add-iqm-quality-score` and record the community rows
- [ ] 4.2 `plans/README.md`; `/code-review`
