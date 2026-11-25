## Why

`add-feedback-evaluation` has a runner and a report, but no real data and no live model run.
The `add-model-feedback` design assumed the dev machine has no NVIDIA GPU and left open which
host runs the first live check. The dev machine now has an RTX 5080 (16 GB), enough disk for
the full MR-ART dataset, and Docker with the NVIDIA container runtime. One machine can run the
whole pipeline: download, export, a served model, the runner and the report. The model server
is the vLLM Docker image, because that is how a deployment would most likely run it.

## What Changes

- A local dev dataset: all of MR-ART (OpenNeuro `ds004173`, BIDS, 436 T1w scans, about
  4.8 GB) downloaded with the existing `download.py` to a folder outside the repository, then
  labelled, sampled and exported to bundles with the existing scripts.
- A project environment (`.venv`) with the sandbox adapter dependencies.
- `sandbox/serving/compose.yaml`: a Docker Compose service for the `vllm/vllm-openai` image
  with a pinned tag. The model, port and weight cache come from environment variables.
- Two served vision models, one at a time: Qwen2.5-VL-7B-Instruct (AWQ) first, then
  LLaVA-OneVision 7B in fp8 (no 4B checkpoint runs on vLLM without remote code).
- A live check of the `openai_compat` adapter against each model, with its findings recorded.
- `sandbox/evaluation/SERVING.md`: how to start the server and point the adapters at it.
- MRIQC 24.0.2 bundles for all 436 scans. The MRIQC chunks run in the Nipoppy study, outside
  the repository. The first full evaluation moved to `add-mosaic-views`.
- Qwen2.5-VL-7B AWQ as the default local model, because it takes higher-resolution views for
  fewer tokens.

## Capabilities

### New Capabilities

- `local-deployment`: run the feedback evaluation end to end on one workstation with a local
  model server.

### Modified Capabilities

- None. The scripts and adapters are used unchanged. A defect found in the live check goes to
  the change that owns the code.

## Impact

- New files: `sandbox/serving/compose.yaml`, `sandbox/serving/env.example`,
  `sandbox/evaluation/SERVING.md`, this change.
- Edits: `plans/README.md` (change table), `sandbox/evaluation/README.md` (link to the local
  workflow).
- Data: about 5 GB under `/media/data/qc-studio/data/`, and model weights (about 15 GB for both
  models) in a cache outside the repository. Nothing is committed.
- Answers two open questions in `add-model-feedback` (host for the first live check, reference
  self-hosted model size). Feeds task 1.4 and section 4 of `add-feedback-evaluation`.
- Compute: local GPU time only; no API cost.
