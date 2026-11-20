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
- [ ] 2.2 Install the sandbox adapter dependencies (`openai`, `anthropic`) into `.venv` only
- [ ] 2.3 Run `run_tests.sh`; all tests pass

## 3. Model serving through Harbor

- [ ] 3.1 Pull the chosen Ollama vision model in Harbor; `curl $OPENAI_BASE_URL/models` lists it
- [ ] 3.2 Live check: `run_feedback.py --adapter openai_compat --model_id <tag> --acknowledge_data_use` on 3 bundles; record schema validity, whether `response_format` is honoured, prompt tokens with and without images, and latency
- [ ] 3.3 Check the Harbor vLLM image for sm_120 support; serve LLaVA-OneVision 4B
- [ ] 3.4 Repeat the live check of 3.2 against vLLM
- [ ] 3.5 Write `sandbox/evaluation/SERVING.md`: Harbor commands, model tags, environment variables, server differences

## 4. First full evaluation run

- [ ] 4.1 `run_eval.py --dry_run` on all bundles; record request count and token estimate
- [ ] 4.2 Run the evaluation with the local model in tmux session `qc-studio-eval`, log `logs/eval.log`
- [ ] 4.3 Write the report with `report.py --seed 20261119`; keep the report outside the repository

## 5. Decisions back to other changes

- [ ] 5.1 Record the host and reference model size as answers to the `add-model-feedback` open questions
- [ ] 5.2 Add the live-check findings to `add-feedback-evaluation` (task 1.4, section 4)
- [ ] 5.3 Link `SERVING.md` from `sandbox/evaluation/README.md`
