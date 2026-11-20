## Why

`add-feedback-evaluation` has a runner and a report, but no real data and no live model run.
The `add-model-feedback` design assumed the dev machine has no NVIDIA GPU and left open which
host runs the first live check. The dev machine now has an RTX 5080 (16 GB), enough disk for
the full MR-ART dataset, and Harbor, which serves Ollama and vLLM in containers. One machine
can run the whole pipeline: download, export, a served model, the runner and the report.

## What Changes

- A local dev dataset: all of MR-ART (OpenNeuro `ds004173`, BIDS, 436 T1w scans, about
  4.8 GB) downloaded with the existing `download.py` to a folder outside the repository, then
  labelled, sampled and exported to bundles with the existing scripts.
- A project environment (`.venv`) with the sandbox adapter dependencies.
- A served vision model behind an OpenAI-compatible endpoint, through Harbor: Ollama first,
  then vLLM with LLaVA-OneVision.
- A live check of the `openai_compat` adapter against each server, with its findings recorded.
- `sandbox/evaluation/SERVING.md`: how to start the server and point the adapters at it.
- A first full evaluation run with a local model.

## Capabilities

### New Capabilities

- `local-deployment`: run the feedback evaluation end to end on one workstation with a local
  model server.

### Modified Capabilities

- None. The scripts and adapters are used unchanged. A defect found in the live check goes to
  the change that owns the code.

## Impact

- New files: `sandbox/evaluation/SERVING.md`, this change.
- Edits: `plans/README.md` (change table), `sandbox/evaluation/README.md` (link to the local
  workflow).
- Data: about 5 GB under `/media/data/qc-studio/data/`, outside the repository. Nothing is
  committed.
- Answers two open questions in `add-model-feedback` (host for the first live check, reference
  self-hosted model size). Feeds task 1.4 and section 4 of `add-feedback-evaluation`.
- Compute: local GPU time only; no API cost.
