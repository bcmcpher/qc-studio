# How the AI Loop Works

Status: walkthrough of the code on the `24-evidence-bundle-export` → `40-*` branch stack.
Tracks [#13](https://github.com/nipoppy/qc-studio/issues/13),
[#24](https://github.com/nipoppy/qc-studio/issues/24) and
[#40](https://github.com/nipoppy/qc-studio/issues/40). For the reasons behind each choice, see
the [Evidence bundle design note](evidence_bundle_design.md).

The AI loop has two paths that share one core:

- The **product path** turns the QC outputs of one scan into an evidence bundle, sends the
  bundle to a model, and stores validated feedback for the rater.
- The **evaluation path** runs the same bundles through several prompt variants and models, and
  scores the feedback against expert labels.

One rule holds on both paths: code computes, the model explains. Percentiles, flags, outlier
scores and the choice of views come from code. The model reads that evidence and writes
structured feedback. The feedback never sets a rating.

## Product path

```{mermaid}
flowchart TB
    subgraph inputs[Pipeline outputs]
        direction LR
        iqms[MRIQC group TSV]
        side[BIDS sidecar]
        img[Base image and mask<br/>named in qc.json]
    end

    subgraph export[Export: ui/evidence_bundle/export.py]
        direction LR
        ctx[context.py<br/>IQM catalog, support tier] --> stats[stats.py<br/>percentiles, flags,<br/>outlier score]
        acq[acquisition.py<br/>protocol signature,<br/>deviations]
        render[render.py<br/>core views] --> rules[view_rules.py<br/>targeted and<br/>overlay views]
    end

    subgraph bundle[Evidence bundle, one per scan]
        direction LR
        bj[bundle.json] --> pkg[PACKAGE.md]
        views[views/*.png]
    end

    subgraph feedback[Model feedback: sandbox/model_adapters/]
        direction LR
        runfb[run_feedback.py] --> adapter[claude.py or<br/>openai_compat.py] --> fbjson[feedback.json<br/>checked by feedback.py]
    end

    panel[QC review panel<br/>planned: add-qc-feedback-panel]

    inputs -- code computes --> export
    export --> bundle
    bundle -- model explains --> feedback
    feedback -.-> panel
```

1. **Export.** `export.py` runs once per participant, session and QC task. It reads the IQMs,
   the sidecar and the images that `qc.json` names. The result is one bundle folder per scan.
2. **Statistics.** `stats.py` gives each IQM a project percentile (robust z within the scan's
   stratum) and a reference percentile when reference data is available. It sets
   direction-aware flags and one multivariate outlier score per scan.
3. **Views.** `render.py` draws three core views at fixed positions. `view_rules.py` adds a
   targeted view when a rule fires (`motion` for bold framewise displacement, `noise` for SNR
   and background metrics) and mask overlay views when the pipeline has a mask.
4. **Bundle.** `bundle.json` holds all evidence. `PACKAGE.md` is a Markdown rendering of it.
   A bundle whose contrast is not supported is still written, with no flags.
5. **Feedback.** `run_feedback.py` finds each bundle and sends it through one model adapter.
   It writes `feedback.json` beside `bundle.json`. A later run keeps it when it is a
   schema-valid reply from the same model, settings and prompt hash. Otherwise it is resent.
6. **Panel (planned).** The QC review page reads `feedback.json` only. The app never calls a
   model.

## One adapter request

```{mermaid}
sequenceDiagram
    participant R as run_feedback.py or run_eval.py
    participant A as ModelAdapter.send()
    participant M as Model endpoint
    participant F as feedback.py

    R->>A: bundle folder
    Note over A: Constructor refuses images<br/>without the data-use flag
    alt bundle is unsupported
        A-->>R: skipped_unsupported result
    else supported or fallback
        A->>A: render_prompt(): prompt.md + PACKAGE.md,<br/>"Rater QC" section removed
        A->>A: prompt_hash() over prompt and images
        A->>M: prompt, images, JSON schema
        M-->>A: reply (JSON or text)
        A->>F: reply_result()
        F->>F: parse_reply(): schema check
        F->>F: check_consistency(): flags, reasons, follow-up
        F-->>A: FeedbackResult (raw reply kept)
        A-->>R: result
    end
    R->>R: write feedback.json
```

- **Data-use flag.** An adapter that sends images needs `--acknowledge_data_use`, for every
  endpoint, local or cloud. The IQMs-only mode sends no images.
- **Rater QC stays out.** `render_prompt()` removes the "Rater QC" section of `PACKAGE.md`, so
  the model judges the scan on its own.
- **Two validation levels.** Schema validation checks the reply's shape. Consistency
  validation checks that each flagged metric is flagged in the bundle and named in a reason, that
  there are 1–7 reasons, and that a non-`pass` decision has a follow-up.
- **Failures are kept.** An invalid reply, a refusal or a transport error is stored in
  `feedback.json` with its error, so the evaluation can count it.

### Endpoints

| Adapter | Endpoint | Use |
|---------|----------|-----|
| `claude` | Anthropic API | Cloud deployment option and benchmark |
| `openai_compat` | Any OpenAI-compatible server, for example vLLM | Self-hosted models on a local GPU or a remote host |

The self-hosted server setup is in `sandbox/evaluation/SERVING.md`. The default local model is
Qwen2.5-VL-7B AWQ.

## Evaluation path

```{mermaid}
flowchart TB
    subgraph data[Labelled data: sandbox/evaluation/]
        direction LR
        dl[download.py<br/>MR-ART from OpenNeuro]
        lab[labels.py<br/>score to pass, uncertain, fail]
        smp[sample.py<br/>seeded, stratified sample]
        bld[build.py<br/>export per acquisition]
    end

    bundles[Evidence bundles]

    subgraph run[run_eval.py]
        direction LR
        stage[Stage one cell per<br/>bundle x variant x model]
        blind[Blind PACKAGE.md<br/>no IDs, site, scanner, rater QC]
        send["ModelAdapter.send()"]
    end

    tsv[results.tsv<br/>one row per scan and cell]
    rep[report.py]
    md[report.md<br/>validity, agreement, kappa,<br/>control measures]

    dl --> lab --> smp --> bld --> bundles
    dl --> bld
    bundles --> stage --> blind --> send
    send --> tsv
    smp -- labels --> tsv
    tsv --> rep --> md
```

A **cell** is one model and one variant. A **variant** is one way to present a bundle:

| Variant | Views sent | Targeted-view reason |
|---------|------------|----------------------|
| `iqms` | none | — |
| `core` | core views | — |
| `core_targeted_stated` | core and targeted views | stated (`targeted <plane>, rule <rule>`) |
| `core_targeted_hidden` | core and targeted views, shuffled | hidden (`<plane> view` only) |

- **Blind package.** In the evaluation the model gets no scan identifiers, no site or scanner
  fields and no rater QC. IQMs, percentiles, flags, the outlier score and the acquisition
  geometry stay. The withheld fields stay in `bundle.json` and `results.tsv` for analysis.
- **Control scans.** `sample.py` marks some clean scans as controls. A control view on a clean
  scan measures how often a targeted view alone makes the model call a problem. The export
  cannot render control views yet, so the control measures are empty for now.
- **Reruns.** Each cell folder records a staging hash. A final reply is never resent, even when
  invalid, so reruns do not inflate schema validity. A changed prompt, bundle or generation
  setting is resent. A changed reply limit gets new cells; the `max_tokens` column tells them apart.
- **Report.** `report.py` reads only `results.tsv`. Per cell it gives schema and consistency
  validity, 3-class and pass/fail agreement with Cohen's kappa, and the control measures.

## Status

| Change | Branch | State |
|--------|--------|-------|
| `add-evidence-bundle-export` | `24-evidence-bundle-export` | Done, archived |
| `add-model-feedback` | `40-model-feedback` | Done, archived |
| `add-feedback-evaluation` | `40-feedback-evaluation` | Runner and report done; dataset and full run open |
| `add-mriqc24-bundles`, `add-local-model-deployment` | `40-local-model-deployment` | Done, archived |
| `fix-eval-rerun-checks` | `40-eval-rerun-checks` | Planned |
| `add-iqm-quality-score`, `add-community-reference`, `add-mosaic-views` | — | Planned |
| `add-qc-feedback-panel` | — | Planned |

The open decisions for the maintainers are in the design note,
[Open questions](evidence_bundle_design.md#open-questions).
