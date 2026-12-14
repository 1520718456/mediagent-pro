# MediAgent Pro

Clinician-supervised AI copilot for drafting outpatient notes, inpatient admission notes, discharge summaries, and searching official Chinese medical-insurance policy sources.

> Educational prototype only. Not a certified medical device or production HIS. It does not diagnose, prescribe, decide reimbursement, or guarantee exhaustive/current policy coverage. Clinicians must review all notes; policy users must verify original documents and local applicability. Do not enter identifiable patient data.

## Features
- FastAPI API + Streamlit clinician workspace
- Three structured clinical note templates with missing-field checks
- No automatic invention of vitals, examination, tests, diagnoses, or treatment
- Optional OpenAI-compatible LLM; deterministic fallback without credentials
- National + provincial/municipal official-domain source registry
- Optional Bing Web Search API restricted to allowlisted official domains
- Local policy document import and keyword retrieval
- Source URL, region, publication/effective dates when known, retrieval time
- SQLite, Docker Compose, pytest

## Run locally (Python 3.11+)
```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows: .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```
In another terminal:
```bash
streamlit run frontend/app.py
```
UI: http://localhost:8501 · API docs: http://localhost:8000/docs

## Optional live policy search
Configure `BING_SEARCH_ENDPOINT` and `BING_SEARCH_API_KEY` in `.env`. Results are filtered against `data/policy_sources.json`. Without credentials, search uses locally imported documents. Search snippets do not prove legal effect or reimbursement eligibility.

## Import policy documents
```bash
curl -X POST http://localhost:8000/api/policies/import -H "Content-Type: application/json" -d '{"filename":"policy.md","content":"# Document title\\nPolicy text...","region":"国家级","source_url":"https://www.nhsa.gov.cn/","published_date":"2026-01-01","effective_date":"2026-02-01"}'
```
Imported content is not automatically verified. Check the original official document and its effective status.

## API
- `POST /api/notes/draft` — draft one of `outpatient`, `inpatient`, `discharge`
- `POST /api/policies/search` — query by region and policy category
- `POST /api/policies/import` — import local Markdown/TXT/HTML policy text
- `GET /api/policies/sources` — list configured official sources

## Coverage caveat
The registry seeds national sources and provincial/municipal domains. It is a source directory, not a complete or continuously synchronized policy database. Province coverage does not imply every prefecture/city rule is indexed. Production requires formal data access, scheduled crawling/import, version control, legal review, and policy-owner verification.

## Security and governance
Demo SQLite is not production-ready. Production needs authentication, RBAC, encryption, access logs, retention/deletion controls, secure deployment, backups, privacy impact assessment, clinical safety validation, and applicable Chinese healthcare/data/regulatory review. No automatic EHR write-back or signature.

## Tests
`pytest -q`

MIT License.
