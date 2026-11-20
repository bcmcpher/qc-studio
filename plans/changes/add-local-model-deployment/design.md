## Context

Background: `add-model-feedback` (archived 2026-11-18) and `add-feedback-evaluation`.

Dev machine (checked 2026-11-20):

- GPU: NVIDIA GeForce RTX 5080, 16 GB, Blackwell (sm_120); driver reports CUDA 13.5.
- 123 GB RAM, 16 cores, 2.1 TB free on `/media/data`.
- Harbor CLI 0.4.10 (containerized LLM services, including `ollama` and `vllm`); podman and
  docker installed.
- No project `.venv` yet.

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
- **Harbor for serving** (user, 2026-11-20). Harbor already runs Ollama and vLLM in
  containers on this machine, so the host needs no CUDA toolkit or `torch`. This keeps the
  "no in-process local adapter" decision of `add-model-feedback`.
- **Ollama first, vLLM second.** Ollama pulls a quantized vision model in one command and
  exposes `/v1`, so it gives the fastest first live check. vLLM serves LLaVA-OneVision, the
  reference self-hosted model in `add-model-feedback`, which Ollama does not offer.
- **Endpoint from Harbor.** `OPENAI_BASE_URL` is `$(harbor url ollama)/v1` (or the vLLM
  equivalent). No URL or port is hard-coded in the repository.
- **Long jobs in tmux.** The full download and the full evaluation run in named tmux sessions
  (`qc-studio-mrart`, `qc-studio-eval`) with logs under `logs/`.

## Risks / Trade-offs

- [Ollama's `/v1` may ignore or partly support `response_format` with a JSON schema] → the
  adapter's `parse_reply` extracts JSON from free text; the live check records schema validity
  per server.
- [The Harbor vLLM image may not support sm_120] → check the image's CUDA version before the
  first run; use a newer image tag through Harbor config if needed.
- [16 GB VRAM] → 4B models in bf16 fit; 8B models need fp8 or AWQ weights; record the
  quantization in the cell's model id.
- [Ollama models are quantized, unlike the Claude runs] → the report names the exact model tag,
  so the comparison is explicit.
- [Local runs are slow: about 1,750 requests per model] → run in tmux; the runner keeps final
  results, so an interrupted run resumes.

## Open Questions

- Which Ollama vision model for the first run: `qwen2.5vl:7b`, `gemma3:12b` or
  `llama3.2-vision:11b`?
- Does the Harbor vLLM image run on sm_120, or is a newer tag needed?
- Do control views (`add-feedback-evaluation` task 1.4) belong in this change or stay there?
