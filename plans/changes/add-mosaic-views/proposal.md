## Why

The bundle's core views are three 256-pixel slices per plane. At that size the `pass` and
`fail` scans of one MR-ART subject look almost the same, and motion ringing and blur do not
show. Qwen2.5-VL, the default local model, spends about one token per 28 × 28 pixels, so it can
take larger views: about 290 tokens for a 768 × 276 view, about 1,340 for 1024 × 1024. A
mosaic covers the whole volume in one image. A view of a good scan with the same protocol may
help the model judge by comparison, but no evaluation has tested views against IQMs alone, and
there is no rule for choosing a reference scan. Video input was considered and set aside: the
video encoders reduce each frame far below the detail that ringing needs (196 tokens per frame
for LLaVA-OneVision), and in 3D T1w scans motion shows within slices, not between them.

## What Changes

- A mosaic view: 12–16 evenly spaced slices along one axis in one image, from the same scene and
  window as the core views.
- Larger core views, sized for Qwen's image budget.
- A reference view: the same views of another scan with the same protocol, chosen by the
  label-free quality score of `add-iqm-quality-score`, from another subject.
- An images-only variant that sends views and acquisition but no IQMs.
- New view sets in the evaluation runner, and the first full evaluation with Qwen as the default
  model on the MRIQC 24.0.2 bundles of all 436 scans (moved from `add-local-model-deployment`).

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `evidence-bundle`: mosaic views, a view size setting and reference views.
- `model-feedback`: an images-only prompt that leaves out the metric sections.
- `feedback-evaluation`: view sets with mosaics, references and images only; the full
  evaluation.

## Impact

- Edits: `ui/evidence_bundle/render.py`, `view_rules.py`, `export.py`, `models.py`,
  `sandbox/model_adapters/base.py` and `prompt.md`, `sandbox/evaluation/run_eval.py` and
  `report.py`, `SERVING.md` (view budget), tests, `plans/README.md`.
- Compute: about 2,600 requests to Qwen (6 view sets × 436 scans), about 2 h on the RTX 5080.
- Depends on `add-iqm-quality-score` (reference choice) and `add-community-reference` (prompt).
