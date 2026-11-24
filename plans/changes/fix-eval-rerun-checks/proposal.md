## Why

The `/code-review` of `add-local-model-deployment` (2026-11-24) found three defects in code from
`add-feedback-evaluation`. Each one lets a stale or mixed result pass as current:

1. `run_eval.py` keys a model's cell folder on `--max_tokens` as given, which is `None` when the
   flag is omitted. If an adapter's default reply limit changes, the key stays the same, and
   `is_done` keeps the old replies. LLaVA-OneVision replies cut off at 2,048 tokens would then
   stay in the results after the limit is raised.
2. The rule "one MRIQC version per evaluation" is checked only for a cell at the same relative
   path as the bundle being planned. Cells at other paths, from another bundle tree, are not
   checked, and `--collect_only` checks nothing.
3. `download.py` removes a partial file only when the size check fails, not when the read raises.
   `write_manifest` can then record an old wrong-size file under the listed remote size.

## What Changes

- `run_eval.py`: the model key hashes the adapter's effective reply limit, so a changed default
  gets new cells. `is_done` also compares the stored adapter settings with the current ones.
- `run_eval.py`: `plan` and `collect` check the MRIQC version of every `cell.json` under
  `--out_dir` against the bundles, and exit 2 on a mismatch.
- `download.py`: `fetch` removes the partial file on any error. `write_manifest` records only
  files whose size on disk equals the listed size.
- Tests for each.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `feedback-evaluation`: resend on a changed reply limit; one MRIQC version for the whole output
  folder; no partial or wrong-size file is kept or recorded.

## Impact

- Edits: `sandbox/evaluation/run_eval.py`, `sandbox/evaluation/download.py`,
  `ui/tests/test_feedback_evaluation.py`, `ui/tests/test_feedback_evaluation_data.py`,
  `plans/README.md` (change table).
- A changed model key gives existing output folders new cell folders for runs without
  `--max_tokens`. No evaluation has run yet on the full data, so nothing is resent.
- Out of scope: the adapters, the bundle export, the evaluation report.
