# IntelliDocs

IntelliDocs is an AI-powered document assistant for uploading PDFs, generating grounded summaries, chatting with document content using RAG, and comparing two documents.

## Technology

- React, TypeScript, Vite, Axios, React Router, Lucide
- Python, FastAPI, Pydantic, SQLAlchemy
- PostgreSQL
- PyMuPDF
- Sentence Transformers and ChromaDB
- Google Gemini API through `google-genai`
- Docker and Docker Compose

## Project Structure

```text
backend/app/
  routers/       Authentication, documents, summary, chat, comparison
  services/      PDF, embeddings, ChromaDB, Gemini, RAG, summary, comparison
  models.py      SQLAlchemy entities
  schemas.py     API request/response models
frontend/src/
  context/       Authentication state
  services/      Axios API client
  types.ts       TypeScript models
  App.tsx        Routed application
```

## Configuration

Copy `backend/.env.example` to `backend/.env` for local backend execution.
For persistent local sessions, set `SECRET_KEY` in `backend/.env` to a unique random value of at least 32 characters; otherwise a new development key is generated each time the backend starts.

Required for real AI responses:

```text
GEMINI_API_KEY=your_google_api_key
GEMINI_MODEL=gemini-2.0-flash
```

Never commit a real API key. Use environment variables or Docker Compose environment overrides.

## Local Backend

```powershell
cd D:\IntelliDocs\backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# Enter your Gemini key in backend/.env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Without `DATABASE_URL`, the backend uses local SQLite for development. PostgreSQL is used by Docker Compose.

## Local Frontend

```powershell
cd D:\IntelliDocs\frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## Docker Compose

Create a root `.env` file containing the Gemini key, a unique JWT secret, and a PostgreSQL password:

```text
GEMINI_API_KEY=your_google_api_key
GEMINI_MODEL=gemini-2.0-flash
SECRET_KEY=a-unique-random-secret-at-least-32-characters-long
POSTGRES_PASSWORD=use-a-unique-url-safe-postgres-password
```

Then run:

```powershell
cd D:\IntelliDocs
docker compose up --build
```

- Frontend: `http://localhost:5173`
- Backend docs: `http://localhost:8000/docs`
- Health: `http://localhost:8000/health`

PostgreSQL, uploaded files, and ChromaDB data use named Docker volumes.

## How RAG Works

1. PyMuPDF extracts text and page text.
2. Text is cleaned and split into overlapping chunks.
3. Sentence Transformer embeddings are stored in ChromaDB by document and user.
4. The question is embedded and relevant chunks are retrieved.
5. Gemini receives only relevant excerpts and must answer from those excerpts.
6. Returned source references contain extracted pages and matching excerpts.

If no relevant chunks pass the similarity threshold, the application says the information was not found.

## API Overview

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/documents/upload`
- `GET /api/documents/`
- `GET /api/documents/{document_id}`
- `DELETE /api/documents/{document_id}`
- `POST /api/documents/{document_id}/summary`
- `POST /api/documents/{document_id}/chat`
- `GET /api/documents/{document_id}/conversations`
- `GET /api/conversations/{conversation_id}`
- `DELETE /api/conversations/{conversation_id}`
- `POST /api/compare`
- `GET /health`

## Testing

```powershell
cd D:\IntelliDocs\backend
pip install -r requirements.txt
pytest
```

Frontend build:

```powershell
cd D:\IntelliDocs\frontend
npm run build
```

External Gemini calls are isolated in the Gemini service and should be mocked in unit tests. Set a real key only for manual or integration testing.

## Security Notes

- Passwords use bcrypt-SHA256 with verification support for existing bcrypt hashes.
- Protected APIs require JWT bearer authentication.
- Document queries are restricted to the authenticated owner.
- Uploaded filenames are replaced with safe server-generated names.
- PDF extension, signature, and size are validated.
- Scanned PDFs are reported as requiring OCR.
- Health reports success only when the configured database is reachable.
