# Allergy Pattern Discovery — project overview

A research and educational platform for analyzing allergy laboratory data,
discovering associations between allergens, and experimenting with
semi-supervised learning.

> **Disclaimer:** This is a research and education tool. It is **not** a
> medical diagnosis application and must not be used for clinical decisions.
> Association rules describe co-occurrence patterns in data, not causation.

## Layout

- `frontend/` — Next.js (App Router) + TypeScript + Tailwind CSS dashboard
- `backend/` — FastAPI service exposing REST endpoints and ML modules
- `data/` — raw / processed / transaction datasets (large files are git-ignored)
- `notebooks/` — Jupyter experiments
- `artifacts/` — model and experiment outputs (git-ignored)
- `reports/` — generated reports (git-ignored)

See `frontend/README.md` and `backend/README.md` for run instructions.
