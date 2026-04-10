# Knowledge Compiler

Local Python toolchain to compile mixed documents into structured, inspectable knowledge artifacts.

Detailed user documentation is available in `USER_GUIDE.md`.

## Scope

The project is a batch compiler, not a chatbot. It ingests local files, normalizes them, classifies their source profile, chunks them, routes each chunk through a prompt pack, validates the response, optionally repairs invalid JSON, consolidates document-level artifacts, and exports reusable outputs.

## Supported inputs

- `.txt`
- `.md`
- `.html`
- `.pdf`
- `.csv`
- `.xlsx`
- `.pptx`
- `.json` for raw documents and ground truth references

Notable source profiles include `policy_pdf`, `policy_docint_json`, `faq_html`, `faq_spreadsheet`, `meeting_transcript`, `markdown_note`, and `unknown_generic`.

## Supported tasks

- `faq_extraction`
- `rules_extraction`
- `concept_extraction`
- `entity_relation_extraction`
- `meeting_extraction`

## Install

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .[dev]
```

## Run

```bash
python -m app.main ingest --input ./data/raw
python -m app.main normalize
python -m app.main classify
python -m app.main chunk
python -m app.main compile --task faq_extraction --backend mock
python -m app.main consolidate --task faq_extraction
python -m app.main export --task faq_extraction --format markdown
```

End-to-end:

```bash
python -m app.main run --input ./data/raw --task faq_extraction --backend mock
```

## Backends

- `mock`: local deterministic backend for tests and dry pipeline checks
- `ollama`: compatible with Ollama HTTP API
- `openai`: compatible with OpenAI chat completions API

Environment variables:

- `OPENAI_API_KEY`
- `OPENAI_BASE_URL`
- `OPENAI_MODEL`
- `OLLAMA_BASE_URL`
- `OLLAMA_MODEL`

## Data layout

Each stage writes artifacts to disk:

- `data/ingested`
- `data/normalized`
- `data/chunks`
- `data/compiled/<task>`
- `data/validated/<task>`
- `data/consolidated/<task>`
- `data/exports/<task>/<format>`
- `data/reports`

## Tests

```bash
pytest
```
