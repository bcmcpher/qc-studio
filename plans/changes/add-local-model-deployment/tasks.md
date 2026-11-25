## 1. Dev dataset — full MR-ART

- [x] 1.1 Fetch metadata and all T1w images: `download.py --data_dir /media/data/qc-studio/data/mrart --subjects all`, in tmux session `qc-studio-mrart`, log `logs/mrart-download.log`
- [x] 1.2 Check the download: 436 T1w scans, sizes match `download.json`; run `bids-validator` on `bids/` and record any warnings
- [x] 1.3 Map labels with `labels.py`; check 129 / 109 / 198 scans per label
- [x] 1.4 Create the Nipoppy study: `uvx nipoppy@0.4.8 init --study /media/data/qc-studio/data/nipoppy --bids-source /media/data/qc-studio/data/mrart/bids --mode symlink`; check `manifest.tsv` (148 participants, session `unnamed`)
- [x] 1.5 Symlink the MRIQC files into the study at `derivatives/mriqc/0.16.1/output/`; point `iqm_path` in `sandbox/evaluation/mrart_qc.json` there
- [x] 1.6 Draw the full-population sample with `sample.py --n_per_stratum 1000 --seed 20261119`
- [x] 1.7 Export bundles with `build.py --data_dir /media/data/qc-studio/data/nipoppy` to `/media/data/qc-studio/data/eval/bundles`; record bundle count and support tiers

As built (section 1, 2026-11-20):

- 1.1: `download.py --subjects all` fetched 1,176 files (4,527 MB) in one run, exit 0, no
  `.part` files left. `.venv` (Python 3.12, standard library only) was created for this step.
- 1.2: 436 T1w scans; all 1,176 sizes match `download.json`. `bids-validator` 3.0.2: no errors.
  Four warning types: `JSON_KEY_RECOMMENDED`, `SIDECAR_KEY_RECOMMENDED` (for example
  `DwellTime`), `GZIP_HEADER_MTIME`, `GZIP_HEADER_FILENAME`. 148 subjects, no session folders.
- 1.3: 129 `pass`, 109 `uncertain`, 198 `fail`, as in the README.
- 1.4: Nipoppy 0.4.8 study at `/media/data/qc-studio/data/nipoppy`. `bids/` is one symlink to
  `data/mrart/bids`. `manifest.tsv` has 148 participants, all with session `unnamed`.
  `global_config.json` is the unedited default.
  Run Nipoppy from `.venv-nipoppy/bin/nipoppy`; `nipoppy status` shows 148 in the manifest and
  148 in `bids/`.
- 1.5: `derivatives/mriqc/0.16.1/output` is a symlink to `data/mrart/derivatives/mriqc`
  (`group_T1w.tsv`, `dataset_description.json`). `mrart_qc.json` now reads
  `derivatives/mriqc/0.16.1/output/group_T1w.tsv`, so `build.py` takes the Nipoppy study as
  `--data_dir`. The raw download folder no longer works as `--data_dir`.
- 1.6: `sample.tsv` holds all 436 scans, 64 of them control scans; seed 20261119.
- 1.7: 436 of 436 bundles (141 `anat_headmotion1`, 147 `anat_headmotion2`, 148
  `anat_standard`), all `supported`, 1,340 views. 32 bundles have one targeted view, 404 have
  none. Bundles are in `/media/data/qc-studio/data/eval/bundles`.
- 2.1: done with section 1, since the export needs the project dependencies.

## 2. Project environment

- [x] 2.1 `uv venv .venv`; `uv pip install -r requirements.txt -r requirements-test.txt`
- [x] 2.2 Install the sandbox adapter dependencies (`openai`, `anthropic`) into `.venv` only
- [x] 2.3 Run `run_tests.sh`; all tests pass

As built (section 2, 2026-11-24):

- 2.2: `uv pip install --python .venv/bin/python "anthropic>=1" "openai>=1.40"` installed
  `openai` 3.58.0 and `anthropic` 2.13.0. The torch and transformers lines of
  `sandbox/requirements-experiments.txt` are not installed: vLLM runs in Docker.
  `model_adapters.openai_compat` and `model_adapters.claude` import.
- 2.3: `run_tests.sh`: 878 passed, none skipped.

## 3. vLLM in Docker

Replanned 2026-11-24 (user): plain Docker instead of Harbor, no Ollama, two models, and an
evaluation on MRIQC 24.0.2 bundles.

- [x] 3.1 Write `sandbox/serving/compose.yaml` (pinned `vllm/vllm-openai` tag, NVIDIA GPU reservation, `VLLM_MODEL`, `VLLM_PORT`, `HF_CACHE`, `VLLM_CACHE`, context length, GPU memory share, images per prompt) and `sandbox/serving/env.example`
- [x] 3.2 Pull the image; check its CUDA and PyTorch build for sm_120; serve Qwen2.5-VL-7B-Instruct AWQ; `curl $OPENAI_BASE_URL/models` lists it
- [x] 3.3 Live check on 3 chunk 0 bundles from MRIQC 24.0.2: `run_feedback.py --adapter openai_compat --model_id <id> --acknowledge_data_use`; record schema validity, whether `response_format` is honoured, prompt tokens with and without images, latency and peak GPU memory
- [x] 3.4 Restart with LLaVA-OneVision 4B; repeat the live check of 3.3 (served: LLaVA-OneVision 7B in fp8, see As built)
- [x] 3.5 Write `sandbox/evaluation/SERVING.md`: compose commands, model ids, environment variables, differences between the two models

As built (section 3, 2026-11-24):

- 3.1: `sandbox/serving/compose.yaml` and `sandbox/serving/env.example`. The example is not
  named `.env.example`: the agent's permission rules block files named `.env*`. Copy it to
  `sandbox/serving/.env`, which git ignores. `VLLM_CACHE` (vLLM compile cache) was added at the
  user's request; both caches are under `/media/data/qc-studio/models/`. The port is bound to
  `127.0.0.1`. The image entrypoint is `vllm serve`, so the model is the first argument.
- 3.2: `vllm/vllm-openai:v0.34.0` (latest release, 2026-11-16; 36 GB unpacked) has vLLM
  0.34.0, torch 2.14.0+cu130, arch list up to `sm_120`; it sees the RTX 5080 as (12, 0).
  `Qwen/Qwen2.5-VL-7B-Instruct-AWQ`: first start about 5 min with the weight download,
  6.67 GiB weights, 52,224-token KV cache. `/v1/models` lists it.
- 3.3: 3 chunk 0 bundles from MRIQC 24.0.2 (sub-000175, one per label), copied to
  `data/eval/livecheck/bundles` so feedback is not written into the export. With images and
  with `--iqms_only`: 6 of 6 `ok`, schema-valid. `response_format` is honoured: every reply is
  pure JSON, `finish_reason` `stop`. Prompt tokens 4,401–4,422 with 3 images, 3,529–3,550
  without (about 290 per image). Completion 154–312 tokens. Latency 1.7–2.1 s with images,
  1.1–1.2 s without. Peak GPU memory 12.5 GB of 16 GB (vLLM reserves 90 %). Reply quality is
  weak: one reply cites `icvs_*` (a real IQM, intracranial volume fraction) as "inter-subject
  variability"; this is for section 5.
- 3.4: no 4B LLaVA-OneVision runs on vLLM 0.34 without remote code.
  `lmms-lab/LLaVA-OneVision-1.5-4B-Instruct` has the architecture
  `LLaVAOneVision1_5_ForConditionalGeneration`, which vLLM does not register; it needs
  `--trust-remote-code`, which the agent's permission check refused. The original
  LLaVA-OneVision has 0.5B, 7B and 72B sizes only. The user chose
  `llava-hf/llava-onevision-qwen2-7b-ov-hf` with `VLLM_EXTRA_ARGS="--quantization fp8"`
  (online fp8). First start about 9 min with the 16 GB fp16 download (cache now 22 GB in
  total). 8.83 GiB weights, 43,008-token KV cache, peak GPU memory 14.6 GB of 16 GB.
  Same 3 bundles: with images 3 of 3 schema-valid, pure JSON, 8,899–8,920 prompt tokens
  (about 1,790 per 768×276 view, six times Qwen), 143–146 completion tokens, 1.6 s. All three
  replies are the same `pass`/`high` text, including the `fail` scan. With `--iqms_only`, 2 of 3
  valid: one reply repeats the `fwhm_*` reasons until `max_tokens` (2,048, 21 s) and is
  invalid; another takes 793 tokens. One IQM-only reply says "the views look normal" with no
  views sent.
- 3.5: `sandbox/evaluation/SERVING.md`: requirements, settings table, start/check/stop steps,
  adapter use, the two checked models side by side, and the 1.5-4B gap.
- Review fixes (2026-11-24): `VLLM_MAX_IMAGES` default 8 (a bundle can have 3 core, 2 flag-rule
  and 3 overlay views; vLLM rejects a request over the limit) and `VLLM_MAX_MODEL_LEN` default
  24576 (8 LLaVA-OneVision views, prompt and a 2,048-token reply). The live checks ran with 4
  and 16384. `SERVING.md` uses `$VLLM_PORT`, not 8000. The section 4 heading, lost in an edit,
  is restored.

## 4. MRIQC 24.0.2 bundles for all scans

- [x] 4.1 Run MRIQC chunks 1–5 in the Nipoppy study (`code/mriqc/`, outside the repository), one at a time in tmux; record the result in the study README
- [x] 4.2 Export 24.0.2 bundles for all 436 scans with `build.py --qc_json mrart_mriqc24_qc.json` to `/media/data/qc-studio/data/eval/bundles-mriqc24`; check 436 bundles and project `n` 435

### As built

- 4.1: chunks 1–5 ran 2026-11-24 04:54–08:36 in tmux `qc-studio-mriqc`, one after another,
  42–50 min each (faster than the 70 min expected). Every chunk `EXIT 0`.
  `processing_status.tsv` has 148 rows, all `mriqc` `24.0.2` `SUCCESS`. `group_T1w.tsv` has
  436 rows for 148 subjects, no duplicate `bids_name`, and the same set as the BIDS T1w files;
  436 per-scan JSONs and HTML reports. Scans per chunk 0–5: 71, 70, 72, 69, 71, 83.
  - Chunk 5 logs `FAILED sub-000103`, a false alarm. The participant was already `SUCCESS`
    from the section 1 test run, so `nipoppy process` found nothing to run and exited
    non-zero; `run_mriqc_chunk.sh` reports any non-zero exit as `FAILED`.
- 4.2: 2026-11-25 in tmux `qc-studio-export`, log `logs/export-mriqc24.log`, 6 min 13 s, `EXIT 0`.
  `--sample data/eval/sample/sample.tsv` (all 436 scans, 64 controls) and `--data_dir` the
  Nipoppy study. 436 bundles (148 standard, 141 headmotion1, 147 headmotion2); every bundle's
  project `n` is 435. The LLaVA container was stopped the same day; it is not needed until
  the evaluation in `add-mosaic-views`.

## 5. First full evaluation run (moved)

Moved to `add-mosaic-views` section 4 (user, 2026-11-24). The evaluation waits for the quality
score, the community reference and the new views, so that it runs once on the final bundles.

## 6. Decisions back to other changes

- [x] 6.1 Record the host and reference model size as answers to the `add-model-feedback` open questions
- [x] 6.2 Add the live-check findings to `add-feedback-evaluation` (task 1.4, section 4)
- [x] 6.3 Link `SERVING.md` from `sandbox/evaluation/README.md`
- [x] 6.4 `SERVING.md`: Qwen2.5-VL-7B AWQ is the default model; LLaVA-OneVision 7B fp8 is an alternative; add the image token table (both models, measured sizes)

As built (section 6, 2026-11-25):

- 6.1: the answers are under the two open questions in the archived
  `2026-11-18-add-model-feedback/design.md`: Qwen2.5-VL-7B AWQ is the reference self-hosted
  model (no 4B LLaVA-OneVision runs without remote code), and the host is the RTX 5080
  workstation.
- 6.2: a findings note after section 4 of `add-feedback-evaluation/tasks.md`. It records that
  the full 24.0.2 export still has no control views (1,308 core and 2 targeted views), so 1.4
  stays open.
- 6.3: workflow step 6 of `sandbox/evaluation/README.md` links `SERVING.md`.
- 6.4: `SERVING.md` names the default and the alternative, and has an "Image tokens" table
  copied from the `add-mosaic-views` design (measured at 768 × 276, Qwen's other sizes by rule).

Review fixes (2026-11-25, `/code-review` of the branch against `40-feedback-evaluation`; the
user asked for all seven findings to be fixed in this change):

- `download.py` writes the MRIQC 0.16.1 files to `derivatives/mriqc/0.16.1/output/`, the path
  `mrart_qc.json` reads since section 1. Before, `build.py` on a plain download exported no
  bundle. An existing download keeps its old layout; the Nipoppy study links to it.
- `run_eval.py`: `check_versions` refuses a bundle folder that mixes MRIQC versions, and
  checks every `cell.json` under `--out_dir` (any path, any model), not only the cell at the
  same path. A `cell.json` without `mriqc_version` is not checked, so an earlier run can resume.
  A `cell.json` that is valid JSON but not an object is resent, not a crash. The results TSV
  has an `mriqc_version` column. This covers defect 2 of `fix-eval-rerun-checks`, except for
  `--collect_only`, which still checks nothing.
- `QCTask.mriqc_version` refuses a JSON number (`24.10` read as 24.1) and treats a blank string
  as no version. `parse_qc_config` logs why a QC config cannot be read.
- `version_note` ignores whitespace and a leading `v` when it compares major versions.
- Spec delta of `add-mriqc24-bundles` refreshed to match. Tests: 885 passed.
