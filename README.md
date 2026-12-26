# AI-Powered Cloud Cost Optimizer (LLM-Driven)

A menu-driven CLI that turns a plain-English project description into a
structured profile, realistic synthetic cloud billing, and an actionable
multi-cloud cost-optimization report — all driven by an LLM.

```
plain-English description
        │  Stage 1 (LLM)  → project_profile.json
        │  Stage 2 (LLM)  → mock_billing.json  (12–20 records)
        │  Stage 3a (math)→ cost analysis
        │  Stage 3b (LLM) → 6–10 recommendations (AWS / Azure / GCP / open-source)
        ▼
  cost_optimization_report.json   →   CLI view / JSON / HTML export
```

## Features

- **Project profile extraction** — exclusively LLM-driven (no rules).
- **Synthetic billing generation** — 12–20 realistic, budget-aware records
  spanning compute, database, storage, networking, and monitoring.
- **Cost analysis & recommendations** — exact deterministic arithmetic plus
  6–10 multi-cloud recommendations with savings, effort, risk, and steps.
- **Menu-driven CLI** — enter descriptions, run analysis, view recommendations,
  export reports.
- **Bonus features** — prompt retry with stricter instructions, JSON Schema
  validation, Azure/GCP billing support, and self-contained HTML export.

## Requirements

- Python 3.10+
- A Hugging Face Inference API token (or an OpenAI-compatible endpoint)

## Setup

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure credentials
copy .env.example .env          # then edit .env and set HF_API_TOKEN
```

`.env` (see `.env.example` for all options):

```dotenv
LLM_PROVIDER=huggingface
HF_API_TOKEN=hf_xxxxxxxxxxxx
LLM_MODEL=meta-llama/Meta-Llama-3-8B-Instruct
```

> **Equivalent providers:** set `LLM_PROVIDER=openai_compatible`, `OPENAI_API_KEY`,
> and optionally `OPENAI_BASE_URL` to use any OpenAI-compatible endpoint.

> **OpenCode inference:** set `LLM_PROVIDER=opencode`, `OPENCODE_API_KEY` (a key
> from the OpenCode Console), and optionally `LLM_MODEL` and `OPENCODE_BASE_URL`.
> For a **Go** subscription the base URL defaults to
> `https://opencode.ai/inference/go/openai/v1`; for pay-as-you-go use
> `https://opencode.ai/inference/openai/v1`. Any text model in your Console works,
> e.g. `deepseek-v4-pro`.

## Usage

```bash
python cost_optimizer.py
```

```
  1. Enter new project description
  2. Run Complete Cost Analysis
  3. View Recommendations
  4. Export Report
  0. Exit
```

1. **Enter a project description** (multi-line; finish with a line `END`) — it is
   saved to `output/project_description.txt` and the profile is extracted immediately.
2. **Run Complete Cost Analysis** — runs the full pipeline and writes
   `output/project_profile.json`, `output/mock_billing.json`, and
   `output/cost_optimization_report.json`.
3. **View Recommendations** — prints the analysis summary and recommendations.
4. **Export Report** — writes timestamped JSON and/or a self-contained HTML report
   to `exports/`.

### Offline demo

Run the full pipeline offline with canned data (no token or network needed):

```bash
python cost_optimizer.py --demo
```

### Example

```
Enter your project description:
We are building a food delivery app for 10,000 users per month. Budget: ₹50,000
per month. Tech stack: Node.js backend, PostgreSQL database, object storage,
monitoring, and basic analytics.
END
```

The profile is extracted (name, `budget_inr_per_month`, `tech_stack`,
`non_functional_requirements`), synthetic billing is generated within a sane band
around the budget, and a report with 6–10 recommendations is produced.

## Running the tests

```bash
pytest -q
```

## Project structure

```
cost_optimizer.py            # entry point
src/
  cli.py                     # menu loop
  config.py                  # Settings loaded from .env
  storage.py                 # atomic UTF-8 JSON/text I/O
  validation.py              # JSON Schemas + validators
  errors.py                  # exception hierarchy
  logging_setup.py           # console + rotating file logging, secret redaction
  llm/
    base.py                  # LLMClient protocol
    hf_client.py             # Hugging Face Inference API
    openai_client.py         # OpenAI-compatible adapter
    fake_client.py           # offline test double
    json_utils.py            # robust JSON extraction
    prompts.py               # stage + retry prompts
    retry.py                 # schema-retry engine with escalation
  pipeline/
    profile.py               # Stage 1
    billing.py               # Stage 2
    analysis.py              # Stage 3a (deterministic)
    recommendations.py       # Stage 3b (LLM)
    report.py                # Stage 3c assembly
    orchestrator.py          # full pipeline
  export/
    json_exporter.py         # timestamped JSON
    html_exporter.py         # self-contained HTML
samples/                     # example input + output artifacts
tests/                       # pytest suite
```

## Design

See [`DESIGN.md`](DESIGN.md) for the full architecture, data schemas, prompt
design, error-handling matrix, and requirement traceability.

## Tools Used

- **OpenCode (DeepSeek V4 Pro)** — assisted with architecture design, code
  structure, prompt engineering, and test authoring. All generated code was
  reviewed, understood, and adapted for this project.
- Python standard library, `huggingface_hub`, `jsonschema`, `pydantic`,
  `python-dotenv`, and `requests`.
