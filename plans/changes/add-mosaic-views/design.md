## Context

Measured 2026-11-24 on vLLM 0.34 (`add-local-model-deployment`), tokens added by one PNG:

| Image | Qwen2.5-VL-7B AWQ | LLaVA-OneVision 7B |
|---|---|---|
| 768 × 276 (current core view) | about 290 (measured) | 1,775 |
| 384 × 384 or smaller | about 190 (rule) | 1,486 (padded to one tile) |
| 1024 × 1024 | about 1,340 (rule) | 7,372 (cap) |

The Qwen rule is one token per 28 × 28 pixels; only the 768 × 276 value is measured for Qwen.
Both models get lossless PNG; detail is lost to resizing (Qwen) or fixed tiles (LLaVA). The
server allows 8 images and 24,576 tokens per request.

## Goals / Non-Goals

**Goals:**

- Views with enough detail for motion and noise artifacts, within Qwen's budget.
- A tested rule for choosing a reference scan, with no ratings.
- An evaluation that separates what views add from what IQMs add.

**Non-Goals:**

- Video input.
- Artifact views that need new volumes (k-space, difference images).
- Fine-tuning a model.

## Decisions

- **Mosaic.** One image, 4 × 4 grid of axial slices spaced evenly within the brain-mask
  bounding box (or MNI z range), same window as the core views, fixed size. One mosaic axis by
  default; a second axis is a setting.
- **View size.** One export setting for the pixel size of core views and the mosaic. The
  default is chosen in task 1.4 so that core + mosaic + reference fit about 8,000 image tokens
  for Qwen. The runner's dry run estimates image tokens per model from the measured table.
- **Reference selection, no ratings.** Candidates have the same protocol signature and another
  subject. Method `best`: the lowest quality score. Method `typical_good`: the median score of
  the best-scored quarter. Method `none`: no reference. The bundle records the reference's
  `bids_name`, its score and the method. A reference is rendered with the same settings and
  labelled as a reference in `PACKAGE.md`.
- **Images only.** A variant that leaves out the metric, outlier and score sections of the
  prompt. It keeps acquisition and support.
- **Evaluation view sets.** `iqms_only`, `images_only` (core + mosaic), `core`, `core_mosaic`,
  `core_mosaic_ref_best`, `core_mosaic_ref_typical`. Qwen is the model; LLaVA-OneVision is
  optional.

## Risks / Trade-offs

- [In MR-ART every subject has a standard scan, so `best` often picks a standard scan of a
  similar head] → candidates exclude the subject; the report states the dataset.
- [A reference doubles image tokens] → the view size is chosen so that the reference set still
  fits.
- [Larger views change every prompt hash] → expected; the full evaluation runs once after the
  views are fixed.

## Open Questions

- Mosaic slice count and axis (task 1.4).
- ~~Is a curated reference per protocol, chosen by a person, worth an extra view set?~~ Not for
  now (user, 2026-11-25).
