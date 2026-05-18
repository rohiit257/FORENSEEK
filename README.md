# FORENSEEK

Multimodal AI forensics platform for images, video, audio, and documents.

## Stack

- **Frontend:** Next.js 14, Tailwind, Shadcn-style UI, Wagmi v2 + RainbowKit (Polygon Amoy)
- **Backend:** FastAPI, PostgreSQL, Groq (llama-3.3-70b-versatile), Hugging Face deepfake model
- **Blockchain:** `ForensicAnchor.sol` on Polygon Amoy (Hardhat)

## Quick start (Docker)

```bash
cp .env.example .env
# Set GROQ_API_KEY and NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID

docker compose up --build
```

- App: http://localhost:3000  
- API: http://localhost:8000/docs  

## Local development

### PostgreSQL

```bash
docker compose up postgres -d
```

### Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
set DATABASE_URL=postgresql://forenseek:forenseek@localhost:5432/forenseek
uvicorn main:app --reload --port 8000
```

Requires **ExifTool** and **ffmpeg** on PATH for full metadata/video analysis.

### Frontend

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

### Smart contract (Polygon Amoy)

Full step-by-step guide: **[contracts/README.md](contracts/README.md)**

```powershell
cd contracts
npm install
npm run compile
npm run deploy:amoy
```

Set `DEPLOYER_PRIVATE_KEY` in the repo root `.env` first (funded with [Amoy MATIC](https://faucet.polygon.technology/)).

## Analysis pipeline

1. Metadata extraction (10%)
2. AI deepfake detection — images (25%)
3. Steganography scan — images (45%)
4. Integrity checks (65%)
5. Groq narrative (80%)
6. Report finalized (100%)

Progress streams over WebSocket `ws://localhost:8000/ws/{job_id}`.

## API

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/upload` | Upload evidence file |
| GET | `/api/analyze/{job_id}` | Job status |
| GET | `/api/report/{job_id}` | Full JSON report |
| GET | `/api/report/{job_id}/pdf` | PDF export |
| POST | `/api/report/{job_id}/anchor` | Record blockchain tx |

## License

MIT
