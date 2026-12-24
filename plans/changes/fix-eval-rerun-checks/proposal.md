## Why

The `/code-review` of `add-local-model-deployment` (2026-11-24) found three defects in code from
`add-feedback-evaluation`. Each one lets a stale or mixed result pass as current. Commit `b7fb517`
(2026-11-25) has since fixed most of the second one. What remains:

1. `run_eval.py` keys a model's cell folder on `--max_tokens` as given, which is `None` when the
   flag is omitted. If an adapter's default reply limit changes, the key stays the same, and
   `is_done` keeps the old replies. LLaVA-OneVision replies cut off at 2,048 tokens would then
   stay in the results after the limit is raised. New cells alone do not solve this: the old
   cells stay in the output folder, and the results do not say which limit a row used.
2. A run checks the MRIQC version of every cell in the output folder, but `--collect_only`
   checks nothing.
3. `download.py` removes a partial file only when the size check fails, not when the read raises.
   `write_manifest` can record an old wrong-size file under the listed remote size, and carries
   earlier entries forward unchecked. `http.client.IncompleteRead` is not an `OSError`, so it
   stops the script before the manifest is written.

## What Changes

- `run_eval.py`: the model key hashes the adapter's effective settings, including the reply
  limit, so a changed default gets new cells. `is_done` also compares the stored adapter settings
  with the current ones. Both ignore `images`: the staged content already covers which views a
  cell sends.
- `run_eval.py`, `report.py`: a `max_tokens` column in the results TSV and a reply limit column in
  the report's cell table, so cells with different limits can be told apart.
- `run_eval.py`: `--collect_only` exits 2 when the cells come from more than one MRIQC version.
- `download.py`: `fetch` removes the partial file on any error, and an incomplete read counts as
  a failed file. `write_manifest` records only files whose size on disk equals the listed size,
  and drops an earlier entry that no longer matches.
- Tests for each.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `feedback-evaluation`: resend on a changed reply limit, and record the limit in the results; the
  MRIQC version check covers collection; no partial or wrong-size file is kept or recorded.

## Impact

- Edits: `sandbox/evaluation/run_eval.py`, `sandbox/evaluation/report.py`,
  `sandbox/evaluation/download.py`, `sandbox/model_adapters/run_feedback.py` (`make_adapter`
  accepts a client), `ui/tests/test_feedback_evaluation.py`,
  `ui/tests/test_feedback_evaluation_data.py`, `plans/README.md`.
- A changed model key gives existing output folders new cell folders for runs without
  `--max_tokens`. No evaluation has run yet on the full data, so nothing is resent.
- `report.py` rejects a results TSV without the new column. `run_eval.py --collect_only` rewrites it.
- Out of scope: the adapter classes, the bundle export, the report's metrics.
