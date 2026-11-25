# local-deployment Specification

## Purpose
Run the evaluation end to end on one workstation: the MR-ART dataset and its MRIQC 24.0.2
bundles outside the repository, and a vision model served by vLLM in Docker behind an
OpenAI-compatible endpoint that the `openai_compat` adapter reaches.

## Requirements

### Requirement: Local dev dataset

The workflow SHALL download the full MR-ART dataset to a folder outside the repository and
SHALL turn it into labelled evidence bundles with the existing evaluation scripts.

#### Scenario: Data stays out of the repository

- **WHEN** the dataset is downloaded and exported
- **THEN** no data, bundle or result file is written inside the repository working tree

#### Scenario: Complete dataset

- **WHEN** the download finishes
- **THEN** all 436 T1w scans and their labels are present, and their sizes match the source
  listing

### Requirement: Local model endpoint

The workflow SHALL serve a vision model behind an OpenAI-compatible endpoint on the
workstation, and the `openai_compat` adapter SHALL reach it through `OPENAI_BASE_URL` and
`--model_id` with no code change.

#### Scenario: Adapter reaches the local server

- **WHEN** `run_feedback.py --adapter openai_compat` runs with `OPENAI_BASE_URL` set to the
  local endpoint
- **THEN** each bundle gets a `feedback.json` that records the endpoint and the model id

#### Scenario: No URL in the repository

- **WHEN** the serving instructions name an endpoint
- **THEN** it comes from environment variables at run time, and no host or port is hard-coded
  in code or in the compose file

### Requirement: Containerized model server

The workflow SHALL start the model server from a Docker Compose file in the repository, with a
pinned vLLM image, the model chosen by an environment variable, and model weights cached outside
the repository.

#### Scenario: Start a model

- **WHEN** `docker compose -f sandbox/serving/compose.yaml up` runs with `VLLM_MODEL`,
  `VLLM_PORT`, `HF_CACHE` and `VLLM_CACHE` set
- **THEN** the server lists that model at `/v1/models` on the GPU, and no file is written inside
  the repository

#### Scenario: Switch model

- **WHEN** the server is restarted with another `VLLM_MODEL`
- **THEN** the compose file is unchanged and the new model is served

### Requirement: Recorded server behaviour

The workflow SHALL record, for each server used, whether it honours `response_format`, whether
the views reach the model, the schema validity rate and the latency per request.

#### Scenario: Live check

- **WHEN** a live check runs on three bundles against a served model
- **THEN** its findings are written to `SERVING.md` and the change's tasks

### Requirement: Bundles from one MRIQC version

The workflow SHALL export bundles from MRIQC 24.0.2 for all 436 scans, after every MRIQC chunk
has run.

#### Scenario: Stable bundle set

- **WHEN** the 24.0.2 bundles are exported
- **THEN** every bundle records MRIQC 24.0.2 and its project statistics cover all 436 scans
