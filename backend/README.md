# Backend — Allergy Pattern Discovery API

FastAPI service exposing dataset metadata, association rules and
semi-supervised experiment results. **Research/education only — not a
medical diagnosis service.**

## Setup

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Run

```bash
# Windows: double-click start.bat or run it from the backend folder
start.bat

# or manually:
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

## Test

```bash
pytest
```

## Layout

- `app/api/` — route handlers (`/api/health`, `/api/datasets`,
  `/api/overview`, `/api/association/rules`, `/api/experiments`)
- `app/core/` — settings/configuration
- `app/schemas/` — Pydantic request/response models
- `app/services/` — dataset registry and results service
- `app/ml/association/` — Apriori & FP-Growth (mlxtend)
- `app/ml/semi_supervised/` — Label Propagation, Label Spreading,
  Self-training wrappers (scikit-learn)
- `app/ml/evaluation/` — metric helpers
- `app/preprocessing/` — transaction/itemset construction

No clustering or deep learning is used. Results are only served from
persisted experiment artifacts; endpoints return explicit empty states when
no experiments have been run.
