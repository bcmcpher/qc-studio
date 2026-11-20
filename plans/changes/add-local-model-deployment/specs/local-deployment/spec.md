## ADDED Requirements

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
- **THEN** they derive it from Harbor at run time, and no host or port is committed

### Requirement: Recorded server behaviour

The workflow SHALL record, for each server used, whether it honours `response_format`, whether
the views reach the model, the schema validity rate and the latency per request.

#### Scenario: Live check

- **WHEN** a live check runs on three bundles against a server
- **THEN** its findings are written to `SERVING.md` and the change's tasks
