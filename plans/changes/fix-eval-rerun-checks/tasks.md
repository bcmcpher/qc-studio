## 1. Reply limit in the cell identity

- [x] 1.1 Test: a run without `--max_tokens`, then the same run with a changed adapter default, writes new cells; the old cells are not reused
- [x] 1.2 `run_eval.py`: pass the adapter's effective `max_tokens` to `model_key`; a dry run still needs no SDK, endpoint or data-use acknowledgement
- [x] 1.3 Test and fix: `is_done` returns False when the stored `settings` differ from the adapter's, ignoring `images`
- [x] 1.4 Test and fix: `max_tokens` column in the results TSV and in the report's cell table

## 2. MRIQC version check on collection

- [x] 2.1 Test: `--collect_only` on an output folder with cells from two MRIQC versions exits 2 and writes no results table; cells without a recorded version are not checked
- [x] 2.2 `run_eval.py`: check the recorded versions before collecting

## 3. No partial or wrong-size download

- [ ] 3.1 Test: a read that raises during `fetch` leaves no `.part` file
- [ ] 3.2 Test: `write_manifest` skips a file whose size differs from the listed size, and drops an earlier entry for it
- [ ] 3.3 Test: an `IncompleteRead` counts as a failed file; the run continues and writes the manifest
- [ ] 3.4 `download.py`: the fixes for 3.1 to 3.3

## 4. Close

- [ ] 4.1 `run_tests.sh`; all tests pass
- [ ] 4.2 `plans/README.md` change table; `/code-review`
