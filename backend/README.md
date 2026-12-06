# DischargeVoice Backend

FastAPI backend for discharge-plan retrieval and AI-assisted text interaction.

## Configuration

Copy `.env.example` to `.env` and set values as needed.

Provider mode options:

- `ASSISTANT_PROVIDER_MODE=rule_based` → deterministic structured-data answers only
- `ASSISTANT_PROVIDER_MODE=external` → force external AI provider
- `ASSISTANT_PROVIDER_MODE=auto` → external AI when key exists, otherwise rule-based fallback

## Run locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## API

- `POST /api/assistant/ask`
  - Header: include an authorization bearer token.
  - Uses only authorized patient discharge-plan context
  - Applies deterministic safety rules before AI/provider output
  - Returns provider/fallback metadata

- `GET /api/discharge-plans/{patient_id}`
  - Header: include an authorization bearer token.
  - Enforces patient-specific authorization

Development tokens:

- `patient-token` (patient `p1`)
- `patient2-token` (patient `p2`)
- `clinician-token`
- `admin-token`
