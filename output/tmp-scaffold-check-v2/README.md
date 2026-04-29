# aurasenseweb-sample

This project was scaffolded from the AurasenseWeb framework starter.

## Quick Start

### 1. Start the backend

Optionally create and activate a virtual environment before installing dependencies.

```bash
cd backend
python -m pip install -e ".[dev]"
python -m uvicorn app.main:create_app --factory --reload
```

If you need environment variables, copy `backend/.env.example` to `backend/.env` and adjust the database connection first.

### 2. Start the frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend runs on `http://localhost:5173` and proxies `/api` requests to `http://localhost:8000`.

## Docker

If this project includes `docker-compose.yml`, you can also start the full stack with:

```bash
docker compose up --build
```
