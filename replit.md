# Biblical RAG

A Retrieval-Augmented Generation (RAG) application for Biblical texts, built with a FastAPI backend and React + TypeScript + Vite frontend.

## Architecture

- **Backend** (`/backend`): Python 3.11+ FastAPI server with Pinecone integration
  - Runs on port 8000
  - Entry point: `backend/main.py`
  - Dependencies: `backend/requirements.txt`

- **Frontend** (`/frontend`): React + TypeScript app built with Vite
  - Runs on port 5000 (proxies `/api/*` to backend at port 8000)
  - Entry point: `frontend/src/App.tsx`
  - Vite config: `frontend/vite.config.ts`

## Running

Use the "Start application" workflow, which starts both:
1. FastAPI backend (`uvicorn`) on port 8000
2. Vite dev server on port 5000

## Stack

- Python 3.11+ / FastAPI / Uvicorn
- React 18 / TypeScript / Vite
- Pinecone (vector database, to be integrated)
- CORS enabled for all origins in development
