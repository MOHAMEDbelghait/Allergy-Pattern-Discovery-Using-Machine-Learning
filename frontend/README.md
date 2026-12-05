# Frontend — Allergy Pattern Discovery Dashboard

Next.js (App Router) + TypeScript + Tailwind CSS dashboard that consumes the
FastAPI backend. Research/education only — not a medical diagnosis tool.

## Setup

```bash
cd frontend
npm install
cp .env.example .env.local
```

## Run

```bash
npm run dev        # http://localhost:3000
npm run build && npm start
npm run typecheck
```

## Backend

Set `NEXT_PUBLIC_API_BASE_URL` in `.env.local` (default
`http://localhost:8000`). The UI shows loading, error and explicit empty
states when the API is unreachable or has no data.

## Structure

- `src/app/` — routes: overview, dataset explorer, association explorer,
  rule analysis, semi-supervised experiments, methodology
- `src/components/` — app shell + shadcn-style UI primitives
- `src/lib/api.ts` — typed REST client for `/api/*` endpoints
- `src/types/` — response types mirroring backend schemas

UI components follow shadcn/ui conventions (`components.json` included for
future `shadcn` CLI use).
