## 1. Dev dataset — full MR-ART

- [ ] 1.1 Fetch metadata and all T1w images: `download.py --data_dir /media/data/qc-studio/data/mrart --subjects all`, in tmux session `qc-studio-mrart`, log `logs/mrart-download.log`
- [ ] 1.2 Check the download: 436 T1w scans, sizes match `download.json`; run `bids-validator` on `bids/` and record any warnings
- [ ] 1.3 Map labels with `labels.py`; check 129 / 109 / 198 scans per label
- [ ] 1.4 Draw the full-population sample with `sample.py --n_per_stratum 1000 --seed 20261119`
- [ ] 1.5 Export bundles with `build.py` to `/media/data/qc-studio/data/eval/bundles`; record bundle count and support tiers

## 2. Project environment

- [ ] 2.1 `uv venv .venv`; `uv pip install -r requirements.txt -r requirements-test.txt`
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
