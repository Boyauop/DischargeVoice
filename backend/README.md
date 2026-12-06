# DischargeVoice Backend

This backend includes a safe text assistant prototype for discharge-plan Q&A.

## Run locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --app-dir backend --reload
```

## API

- `POST /api/assistant/ask`
  - Requires `Authorization: ******
  - Uses only structured discharge-plan data
  - Applies deterministic safety rules before answering

Development tokens:

- `patient-token` (patient `p1`)
- `patient2-token` (patient `p2`)
- `clinician-token`
- `admin-token`
