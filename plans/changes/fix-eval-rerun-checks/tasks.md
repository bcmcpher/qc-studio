## 1. Reply limit in the cell identity

- [ ] 1.1 Test: a run without `--max_tokens`, then the same run with a changed adapter default, writes new cells; the old cells are not reused
- [ ] 1.2 `run_eval.py`: pass the adapter's effective `max_tokens` to `model_key`
- [ ] 1.3 Test and fix: `is_done` returns False when the stored `settings` differ from the adapter's

## 2. One MRIQC version per output folder

- [ ] 2.1 Test: an `--out_dir` with a 0.16.1 cell at a path that no 24.0.2 bundle maps to; `run_eval.py` exits 2 and names the cell
- [ ] 2.2 Test: `--collect_only` on an output folder with cells from two MRIQC versions exits 2
- [ ] 2.3 `run_eval.py`: read the MRIQC version of every `cell.json` under `--out_dir` once, and check it in `plan` and `collect`

## 3. No partial or wrong-size download

- [ ] 3.1 Test: a read that raises during `fetch` leaves no `.part` file
- [ ] 3.2 Test: `write_manifest` skips a file whose size differs from the listed size
- [ ] 3.3 `download.py`: remove the partial file on any error in `fetch`; record only size-matched files

## 4. Close

- [ ] 4.1 `run_tests.sh`; all tests pass
- [ ] 4.2 `plans/README.md` change table; `/code-review`
