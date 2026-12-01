# Serving a local model with vLLM

The `openai_compat` model adapter sends evidence bundles to any OpenAI-compatible endpoint.
This guide runs that endpoint on one local NVIDIA GPU with vLLM in Docker. The server holds
one model at a time.

## Requirements

- Docker with the NVIDIA runtime (NVIDIA Container Toolkit).
- One NVIDIA GPU with 16 GB or more. The settings below were checked on an RTX 5080
  (16 GB, compute capability sm_120).
- The project environment `.venv` with `openai` installed (see `README.md`).

## Files

| File | Purpose |
|------|---------|
| `sandbox/serving/compose.yaml` | The vLLM service: pinned image `vllm/vllm-openai:v0.34.0`, GPU reservation, port, caches, server arguments |
| `sandbox/serving/env.example` | The settings, with defaults. Copy it to `sandbox/serving/.env`, which git ignores |

## Settings

| Variable | Required | Meaning |
|----------|----------|---------|
| `VLLM_MODEL` | yes | Hugging Face repository id of the model. vLLM serves the model under this id. |
| `VLLM_PORT` | yes | Host port of the API. The port is bound to `127.0.0.1` only. |
| `HF_CACHE` | yes | Host folder for downloaded weights. Keep it outside the repository. |
| `VLLM_CACHE` | yes | Host folder for the vLLM compile cache. It makes later starts faster. |
| `HF_TOKEN` | no | Hugging Face token, for gated models only. |
| `VLLM_MAX_MODEL_LEN` | no | Context length in tokens. Default 24576: 8 LLaVA-OneVision views, the prompt and the reply fit. |
| `VLLM_GPU_MEMORY_UTILIZATION` | no | Share of GPU memory that vLLM reserves. Default 0.90. |
| `VLLM_MAX_IMAGES` | no | Images per request. Default 8, the most views a bundle can have (3 core, rule views, 3 mask overlays). MR-ART T1w bundles have 3 or 4. |
| `VLLM_EXTRA_ARGS` | no | More `vllm serve` arguments, for example `--quantization fp8`. |

A variable set in the shell overrides the value in the env file.

## Start, check and stop the server

Run these commands from the repository root.

1. Copy the settings: `cp sandbox/serving/env.example sandbox/serving/.env`.
2. Edit `sandbox/serving/.env` if the defaults do not fit your machine.
3. Start the server:

   ```bash
   docker compose -f sandbox/serving/compose.yaml --env-file sandbox/serving/.env up -d
   ```

4. Follow the log until it shows `Application startup complete`. The first start downloads
   the weights.

   ```bash
   docker compose -f sandbox/serving/compose.yaml --env-file sandbox/serving/.env logs -f
   ```

5. Set `VLLM_PORT` in the shell to the value in `.env`. Check that the model is served: `curl http://localhost:$VLLM_PORT/v1/models`.
6. Stop the server:

   ```bash
   docker compose -f sandbox/serving/compose.yaml --env-file sandbox/serving/.env down
   ```

To change the model, stop the server, set `VLLM_MODEL` (and `VLLM_EXTRA_ARGS` if needed), and
start it again.

The container runs as root, so the files in the two cache folders belong to root.

## Point the adapters at the server

Set the endpoint, then give the model id that the server lists:

```bash
export OPENAI_BASE_URL=http://localhost:$VLLM_PORT/v1
.venv/bin/python sandbox/model_adapters/run_feedback.py BUNDLE_ROOT --adapter openai_compat \
    --model_id Qwen/Qwen2.5-VL-7B-Instruct-AWQ --acknowledge_data_use
```

`run_feedback.py` writes `feedback.json` beside each `bundle.json`. Run it on a copy of the
bundles if the export must stay unchanged. `run_eval.py` takes the same adapter options.

## Serve from a remote host

The same compose file runs on a remote GPU host. The bundles and the adapters stay on your
machine; only the requests go to the host. The server binds its port to `127.0.0.1` on the
host, so the network cannot reach it. Reach it through an SSH tunnel.

The qc-studio app does not call the model. The adapters call it and write `feedback.json`,
which the app reads. Run the adapters in the qc-studio environment while the tunnel is open.

1. On the remote host, clone the repository and start the server as in
   [Start, check and stop the server](#start-check-and-stop-the-server). For a new cloud
   VM, first do the steps in [Prepare a cloud VM](#prepare-a-cloud-vm).
2. On your machine, open a tunnel from a local port to the server port on the host:

   ```bash
   ssh -N -L 8000:127.0.0.1:$VLLM_PORT user@gpu-host
   ```

   To keep the tunnel settings in one place, see [SSH configuration](#ssh-configuration).

3. In a second shell, check the tunnel: `curl http://localhost:8000/v1/models`.
4. Point the adapters at the tunnel:

   ```bash
   export OPENAI_BASE_URL=http://localhost:8000/v1
   .venv/bin/python sandbox/evaluation/run_eval.py BUNDLE_ROOT --out_dir RUNS --adapter openai_compat \
       --model_id Qwen/Qwen2.5-VL-7B-Instruct-AWQ --acknowledge_data_use --dry_run
   ```

5. Remove `--dry_run` to send the requests.

The evaluation names each cell folder with a hash of the endpoint, so a run through the tunnel
and a run against a local server get different folders. Use the same local port each time to
keep one folder per model.

Sending views to a remote host sends image data off your machine. Confirm that the data-use
terms of the dataset allow it before you pass `--acknowledge_data_use`. MR-ART is CC0.
For a cloud VM, also confirm that the provider region is acceptable for the data.

### Prepare a cloud VM

These steps prepare a cloud VM on which you have root access. They are not yet checked on a
real deployment.

The VM needs:

- One NVIDIA GPU with 16 GB or more. A 24 GB GPU (for example L4 or A10) gives headroom.
  Confirm that vLLM 0.34 supports the GPU's compute capability. Older GPUs such as the T4
  (sm_75) can lack kernels for some quantization formats.
- Ubuntu 22.04 or 24.04.
- 60 GB or more of disk. The vLLM image is about 10 GB, Qwen2.5-VL-7B AWQ about 6.5 GB and
  LLaVA-OneVision about 16 GB. Put the caches on a persistent volume if the provider has one.
- A firewall rule (security group) that allows inbound SSH (port 22) only.

Do not open the vLLM port in the firewall. The server has no authentication, so anyone who can
reach the port can use the model.

Set up the host:

1. Install the NVIDIA driver. Check it with `nvidia-smi`.
2. Install Docker Engine and the Docker Compose plugin from Docker's repository.
3. Add your user to the `docker` group: `sudo usermod -aG docker $USER`. Log out and in again.
4. Install the NVIDIA Container Toolkit from NVIDIA's repository.
5. Configure Docker to use it, then restart Docker:

   ```bash
   sudo nvidia-ctk runtime configure --runtime=docker
   sudo systemctl restart docker
   ```

6. Check that containers see the GPU: `docker run --rm --gpus all ubuntu nvidia-smi`.

Start the server:

1. Clone the repository and check out the branch that holds `sandbox/serving/`.
2. Copy the settings: `cp sandbox/serving/env.example sandbox/serving/.env`.
3. In `.env`, set `HF_CACHE` and `VLLM_CACHE` to folders on the VM. The default paths belong to
   a different machine.
4. Start the server and check it on the VM as in
   [Start, check and stop the server](#start-check-and-stop-the-server).

The compose file has no restart policy. After the VM restarts, start the server again by hand.
A GPU VM costs money while it runs, so stop the VM after each run. The weights and the compile
cache stay on the disk, so the next start is faster.

### SSH configuration

Put the tunnel in `~/.ssh/config` on your machine, so one short command opens it:

```text
Host qc-vllm
    HostName <VM address>
    User <user>
    LocalForward 8000 127.0.0.1:8000
    ServerAliveInterval 30
    ExitOnForwardFailure yes
```

Replace the second `8000` with `VLLM_PORT` if you changed it on the VM. Then open the tunnel
with `ssh -N qc-vllm`. `ExitOnForwardFailure` makes `ssh` stop with an error if the local port
is already in use, instead of running without a tunnel.

### Expose the API securely (optional)

The SSH tunnel is the supported access method. Use the setup in this section only when clients
cannot have SSH access to the VM, for example several raters on different machines. It is not
yet checked on a real deployment, and the repository files do not implement it.

A secure API needs all four of these layers. Do not use one without the others.

1. **API key.** Start vLLM with a key. vLLM then rejects `/v1` requests that do not send it.
   Pass the key in the `VLLM_API_KEY` environment variable, not with `--api-key` in
   `VLLM_EXTRA_ARGS`: a command-line argument is visible in `ps` and `docker inspect`. This
   needs one line in the `environment:` block of `compose.yaml`:

   ```yaml
   VLLM_API_KEY: "${VLLM_API_KEY:?set VLLM_API_KEY}"
   ```

   Generate the key with `openssl rand -hex 32` and keep it in `.env`, which git ignores.
2. **TLS.** Keep the vLLM port bound to `127.0.0.1`. Put a reverse proxy (for example Caddy
   or nginx) in front of it on port 443 with a certificate for a domain name. Without TLS, the
   key and the images cross the network in plain text. Caddy gets and renews a certificate
   automatically.
3. **Path filter.** Let the proxy forward `/v1/*` only. The vLLM key protects the `/v1` paths;
   other paths, such as `/metrics` and `/health`, stay open.
4. **Firewall.** Open port 443 only to the addresses of known clients, not to the whole
   internet. Keep port 8000 closed.

On each client, set the address and the key:

```bash
export OPENAI_BASE_URL=https://<domain>/v1
export OPENAI_API_KEY=<key>
```

The `openai_compat` adapter sends `OPENAI_API_KEY` with each request. It sends the placeholder
`EMPTY` when the variable is not set.

Also consider:

- Give each client its own key if the proxy supports it, so you can revoke one client without
  changing all of them. vLLM itself accepts one key.
- Change the key when a person leaves the project or a machine is lost.
- Add a request rate limit in the proxy, so a leaked key cannot use the GPU without limit.
- Check what the proxy logs. Do not log request bodies: they hold the images and the evidence
  bundle text.
- A private network (for example WireGuard or Tailscale) is a middle option. It gives each
  client access without SSH accounts and without a public port. Keep the API key on it too.

The evaluation names each cell folder with a hash of the endpoint. A run through the HTTPS
address and a run through a tunnel get different folders.

Any other OpenAI-compatible server also works, for example a hosted endpoint. Set
`OPENAI_BASE_URL` to its `/v1` address and `OPENAI_API_KEY` to its key. The server must accept
image parts and should accept `response_format` with a JSON schema. If it ignores the schema,
`feedback.py` still extracts the JSON object from a free-text reply.

## Checked models

Qwen2.5-VL-7B AWQ is the default model. LLaVA-OneVision 7B fp8 is an alternative. Qwen uses
about one sixth of LLaVA-OneVision's image tokens per view, so it can take larger views in the
same context.

Both models were checked on 3 bundles from MRIQC 24.0.2 (2026-11-24, vLLM 0.34.0).

| | Qwen2.5-VL-7B AWQ | LLaVA-OneVision 7B fp8 |
|---|---|---|
| `VLLM_MODEL` | `Qwen/Qwen2.5-VL-7B-Instruct-AWQ` | `llava-hf/llava-onevision-qwen2-7b-ov-hf` |
| `VLLM_EXTRA_ARGS` | none | `--quantization fp8` |
| Download | about 6.5 GB | about 16 GB (fp16; quantized at load) |
| Weights on the GPU | 6.67 GiB | 8.83 GiB |
| KV cache | 52,224 tokens | 43,008 tokens |
| Peak GPU memory | 12.5 GB | 14.6 GB |
| Prompt tokens, 3 views | about 4,400 | about 8,900 |
| Prompt tokens, no views | about 3,540 | about 3,530 |
| Tokens per 768×276 view | about 290 | about 1,790 |
| Latency per request | 1.1–2.1 s | 1.6 s; up to 21 s for a runaway reply |
| Schema-valid replies | 6 of 6 | 5 of 6 |

Both models honour `response_format`: the replies are plain JSON. Differences:

- LLaVA-OneVision gave the same `pass` reply for all three scans with views, including the
  scan rated `fail`.
- LLaVA-OneVision repeated its reasons until `max_tokens` on one request without views. That
  reply is cut off and invalid.
- Both models misdescribe evidence: Qwen called `icvs_*` (intracranial volume fractions)
  "inter-subject variability", and LLaVA-OneVision described views in a request without views.

These checks show that the server works. They do not measure model quality; the evaluation
does that.

### Image tokens

Tokens that one PNG view adds to a request (vLLM 0.34.0):

| Image size | Qwen2.5-VL-7B AWQ | LLaVA-OneVision 7B fp8 |
|------------|-------------------|------------------------|
| 768 × 276 (core view) | about 290 (measured) | 1,775 (measured) |
| 384 × 384 or smaller | about 190 (rule) | 1,486 (padded to one tile) |
| 1024 × 1024 | about 1,340 (rule) | 7,372 (cap) |

Qwen uses about one token per 28 × 28 pixels. Only the 768 × 276 value is measured for Qwen.
LLaVA-OneVision pads a small image to one tile and caps a large one at 7,372 tokens.

## Models that do not run

`lmms-lab/LLaVA-OneVision-1.5-4B-Instruct` needs `--trust-remote-code` on vLLM 0.34, because
vLLM has no built-in support for its architecture. The original LLaVA-OneVision has no 4B
size.
