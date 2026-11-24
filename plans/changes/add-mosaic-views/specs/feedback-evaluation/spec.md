## ADDED Requirements

### Requirement: Mosaic and reference view sets

The evaluation runner SHALL offer the view sets `images_only`, `core_mosaic`,
`core_mosaic_ref_best` and `core_mosaic_ref_typical` beside the existing ones, and its dry run
SHALL estimate image tokens per model.

#### Scenario: Reference view set

- **WHEN** the view set is `core_mosaic_ref_best`
- **THEN** the request has the core views, the mosaic and the reference views chosen by method
  `best`, and the result row records the view set

#### Scenario: Dry run with images

- **WHEN** the dry run covers an image view set for a named model
- **THEN** it prints the image token estimate for that model

### Requirement: Full evaluation with the default model

The first full evaluation SHALL run Qwen2.5-VL-7B on the MRIQC 24.0.2 bundles of all 436 scans,
exported once with the final views, over every view set.

#### Scenario: One bundle set

- **WHEN** the evaluation runs
- **THEN** every bundle records MRIQC 24.0.2 and the same view settings, and its project
  statistics cover all 436 scans
