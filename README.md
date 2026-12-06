# DischargeVoice

DischargeVoice is a healthcare discharge-support prototype that helps patients understand clinician-provided discharge instructions through a secure dashboard and an AI-assisted text experience.

## Repository structure

- `/backend` — FastAPI API for authenticated discharge-plan retrieval and assistant Q&A
- `/frontend` — React + TypeScript + Vite patient dashboard with chat UI

## Safety constraints

DischargeVoice Assistant is not a diagnostic or prescribing tool. It:

- Uses authenticated, authorized discharge-plan records.
- Applies deterministic safety rules before responses.
- Never invents medications, doses, appointments, or clinician decisions.
- Escalates emergencies to immediate professional care.

## Local development

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Set `VITE_API_BASE_URL` in `frontend/.env` if backend is not running on `http://127.0.0.1:8000`.
