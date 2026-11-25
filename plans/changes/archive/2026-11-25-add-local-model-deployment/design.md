## Context

Background: `add-model-feedback` (archived 2026-11-18) and `add-feedback-evaluation`.

Dev machine (checked 2026-11-20):

- GPU: NVIDIA GeForce RTX 5080, 16 GB, Blackwell (sm_120); driver reports CUDA 13.5.
- 123 GB RAM, 16 cores, 2.1 TB free on `/media/data`.
- Harbor CLI 0.4.10 (containerized LLM services, including `ollama` and `vllm`); podman and
  docker installed.
- No project `.venv` yet.

Checked 2026-11-24: Docker 29.10 with the `nvidia` runtime registered, NVIDIA Container Toolkit
1.20.2, driver 620.70.06. No vLLM image is pulled. MRIQC 24.0.2 chunk 0 (71 scans) is done and
its bundles are exported (`add-mriqc24-bundles`).

## Goals / Non-Goals

**Goals:**

- Run `download.py` → `labels.py` → `sample.py` → `build.py` → `run_eval.py` → `report.py` on
  the full MR-ART dataset on one machine.
- A local OpenAI-compatible endpoint that the `openai_compat` adapter uses without code changes.
- Recorded behaviour of each server: structured output, image input, validity, latency.

**Non-Goals:**

- Choosing the default adapter or view set (`add-feedback-evaluation` section 4).
- Production or multi-user model hosting.
- Changing the adapters, the export or the evaluation scripts. A defect found here goes to the
  change that owns the code.

## Decisions

- **Full MR-ART as the dev dataset** (user, 2026-11-20). It is BIDS, CC0 and small (about
  4.8 GB), so there is no reason to subset it. `download.py --subjects all` already supports it.
- **Data root outside the repository:** `/media/data/qc-studio/data/mrart` for the download,
  `/media/data/qc-studio/data/eval/` for labels, sample, bundles and runs. It is a sibling of
  the repository, so the scripts' inside-repo guards pass.
- **Nipoppy study over the download** (user, 2026-11-20). QC-Studio reads Nipoppy datasets,
  so the bundles are exported from a Nipoppy study at `/media/data/qc-studio/data/nipoppy`.
  `nipoppy init --bids-source … --mode symlink` makes the study's `bids/` one symlink to the
  download's `bids/`, so the images exist once. Nipoppy is not a qc-studio dependency, so it
  has its own venv, `.venv-nipoppy` (Python 3.12, `nipoppy==0.4.8`), beside the project's
  `.venv`; git ignores both (user, 2026-11-20). The study was initialised with
  `uvx nipoppy@0.4.8` before that venv existed. MR-ART has no session folders, so the manifest has session
  `unnamed`.
- **MRIQC in the Nipoppy derivative layout** (user, 2026-11-20). The study's
  `derivatives/mriqc/0.16.1/output/` is a symlink to the download's `derivatives/mriqc/`, and
  `mrart_qc.json` points `iqm_path` there. The download layout stays as `download.py` writes it.
- **Full-population sample.** `sample.py --n_per_stratum 1000 --seed 20261119` takes every scan
  in each label × acquisition stratum (a smaller stratum gives all), and still writes
  `sample.tsv` and `sample.json` for `run_eval.py --labels`. Smaller samples for quick checks
  use a lower `--n_per_stratum`.
- **vLLM in plain Docker** (user, 2026-11-24; replaces "Harbor for serving" and "Ollama
  first" of 2026-11-20). The server is the official `vllm/vllm-openai` image run with the NVIDIA
  runtime, as a deployment would run it. The host needs no CUDA toolkit or `torch`, which keeps
  the "no in-process local adapter" decision of `add-model-feedback`. Harbor and Ollama are not
  used.
- **Compose file in the repository** (user, 2026-11-24). `sandbox/serving/compose.yaml` holds
  the service: a pinned image tag, the GPU reservation, the OpenAI-compatible port, and the vLLM
  arguments (context length, GPU memory share, images per prompt). `VLLM_MODEL`, `VLLM_PORT` and
  `HF_CACHE` and `VLLM_CACHE` (vLLM compile cache) come from the environment (`env.example` lists them; copy it to `.env`). The weight cache is outside
  the repository, under `/media/data/qc-studio/models/`.
- **Two models, one at a time** (user, 2026-11-24). Qwen2.5-VL-7B-Instruct with AWQ weights
  first: a common vision model in vLLM, and 4-bit 7B weights leave room for images in 16 GB.
  Then LLaVA-OneVision 4B, the reference self-hosted model of `add-model-feedback`. The 16 GB
  card holds one model, so the server is restarted with the other `VLLM_MODEL`. If vLLM cannot
  serve one of them, the live check records why.
- **LLaVA-OneVision 7B in fp8 instead of 4B** (user, 2026-11-24). The only 4B checkpoint,
  LLaVA-OneVision 1.5, needs `--trust-remote-code` on vLLM 0.34, and the original
  LLaVA-OneVision has no 4B size. `llava-hf/llava-onevision-qwen2-7b-ov-hf` is served with
  online fp8 quantization (`--quantization fp8`) and fits in 16 GB. The report names it.
- **Endpoint from the environment.** `OPENAI_BASE_URL` is `http://localhost:$VLLM_PORT/v1`, set
  by the user. No URL or port is hard-coded in code or in the compose file.
- **Evaluation on MRIQC 24.0.2, all scans** (user, 2026-11-24). Project percentiles come from
  every bundle in the export, so adding chunks later would change every bundle and resend every
  finished cell. The live checks use chunk 0 bundles. MRIQC chunks 1–5 run (in the study's
  `code/mriqc/`) before the evaluation, which then runs once on 24.0.2 bundles for all 436 scans.
  The 0.16.1 bundles stay as they are and are not evaluated in this change.
- **Long jobs in tmux.** The full download and the full evaluation run in named tmux sessions
  (`qc-studio-mrart`, `qc-studio-eval`) with logs under `logs/`.

- **Qwen as the default model** (user, 2026-11-24). Qwen2.5-VL spends about one token per
  28 × 28 pixels; LLaVA-OneVision pads small images to 1,486 tokens and caps a large one at
  7,372. Qwen takes higher-resolution views in the same budget.
- **Full evaluation moved** (user, 2026-11-24) to `add-mosaic-views`, after
  `add-iqm-quality-score` and `add-community-reference`. The live check showed that the
  bundles' within-study flags and outlier score carry almost no signal on MR-ART, so an
  evaluation now would mostly measure that.

## Risks / Trade-offs

- [vLLM may handle `response_format` with a JSON schema differently per model] → the adapter's
  `parse_reply` extracts JSON from free text; the live check records schema validity per model.
- [The vLLM image may not support sm_120] → check the image's CUDA and PyTorch build before the
  first run; pin a newer tag in `compose.yaml` if needed.
- [vLLM may not support LLaVA-OneVision 1.5] → serve the original LLaVA-OneVision if it does
  not, and record the gap.
- [16 GB VRAM] → 4B models in bf16 fit; 8B models need fp8 or AWQ weights; record the
  quantization in the cell's model id.
- [The AWQ model is quantized, unlike the Claude runs] → the report names the exact model id,
  so the comparison is explicit.
- [24.0.2 IQMs differ from 0.16.1, and `fber` is −1 on about half the scans] → the evaluation
  reports on 24.0.2 only; the README lists `fber` as a known limit.
- [Local runs are slow: about 1,750 requests per model] → run in tmux; the runner keeps final
  results, so an interrupted run resumes.

## Open Questions

- Which vLLM image tag runs on sm_120? Answered: `v0.34.0` (task 3.2).
- Which LLaVA-OneVision 4B checkpoint vLLM serves? Answered: none without remote code; 7B in fp8 instead (task 3.4).
- Do control views (`add-feedback-evaluation` task 1.4) belong in this change or stay there?
  Answered: they stay in `add-feedback-evaluation` 1.4. The full 24.0.2 export has none (task 6.2).
