# IntelliDocs – AI-Powered PDF Assistant

IntelliDocs is an AI-powered web application that helps users understand and work with PDF documents. Users can upload documents, generate AI summaries, ask questions about document content, and compare two PDFs.

The application uses **Retrieval-Augmented Generation (RAG)** to retrieve relevant information from uploaded documents and generate context-aware answers with source page references.

---

## Features

- **PDF Upload:** Upload and manage PDF documents.
- **AI Summarization:** Generate summaries of lengthy PDF documents.
- **Chat with PDFs:** Ask questions about uploaded documents using natural language.
- **RAG-Based Search:** Retrieve relevant document content using embeddings and vector search.
- **Source References:** Display relevant document pages to support generated answers.
- **Document Comparison:** Compare two PDF documents and identify similarities and differences.
- **User Authentication:** Register, log in, and securely access personal documents.
- **Conversation History:** View and manage previous document conversations.
- **Document Management:** View and delete uploaded documents.

---

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| UI | CSS, Lucide React |
| Routing | React Router |
| API Communication | Axios |
| Backend | Python, FastAPI, Pydantic |
| ORM | SQLAlchemy |
| Database | SQLite, PostgreSQL |
| PDF Processing | PyMuPDF |
| Text Embeddings | Sentence Transformers |
| Vector Database | ChromaDB |
| AI Integration | Google Gemini API |
| Authentication | JWT, Password Hashing |
| Containerization | Docker, Docker Compose |

---

## System Architecture

IntelliDocs follows a document-processing pipeline combined with Retrieval-Augmented Generation.

```text
              USER
                |
                v
        React Frontend
                |
                v
          FastAPI Backend
                |
                v
          PDF Processing
             (PyMuPDF)
                |
                v
          Text Extraction
                |
                v
          Text Chunking
                |
                v
       Sentence Transformers
          (Embeddings)
                |
                v
           ChromaDB
         (Vector Storage)
                |
                v
       Relevant Information
           Retrieval
                |
                v
          Google Gemini
                |
                v
       Answer with Sources
                |
                v
          React Frontend
```

### How RAG Works

1. A user uploads a PDF document.
2. The backend validates the PDF and extracts its text and page information.
3. The extracted text is divided into smaller overlapping chunks.
4. Sentence Transformers convert the chunks into numerical embeddings.
5. ChromaDB stores the embeddings with document, user, and page information.
6. When a user asks a question, the application retrieves relevant chunks.
7. The retrieved information is provided to Gemini as context.
8. Gemini generates a response based on the retrieved content.
9. The application displays the answer with relevant source references.

This approach helps users find information in lengthy documents without manually reading every page.

---

## Project Structure

```text
IntelliDocs/
│
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   │   ├── auth.py
│   │   │   ├── documents.py
│   │   │   ├── summary.py
│   │   │   ├── chat.py
│   │   │   └── comparison.py
│   │   │
│   │   ├── services/
│   │   │   ├── pdf_processor.py
│   │   │   ├── embedding_service.py
│   │   │   ├── vector_store.py
│   │   │   ├── gemini_service.py
│   │   │   ├── rag_service.py
│   │   │   ├── summary_service.py
│   │   │   └── comparison_service.py
│   │   │
│   │   ├── tests/
│   │   │   └── test_api.py
│   │   │
│   │   ├── utils/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── dependencies.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   └── security.py
│   │
│   ├── requirements.txt
│   ├── pytest.ini
│   └── .env.example
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── context/
│   │   ├── services/
│   │   ├── App.tsx
│   │   ├── App.css
│   │   ├── index.css
│   │   ├── main.tsx
│   │   └── types.ts
│   │
│   ├── package.json
│   ├── package-lock.json
│   ├── index.html
│   └── Dockerfile
│
├── docker-compose.yml
├── PROJECT_PROGRESS.md
├── .gitignore
└── README.md
```

---

## Getting Started

### Prerequisites

Install the following:

- Python 3.11 or later
- Node.js and npm
- Git
- Google Gemini API key

Docker Desktop is optional for local development.

### 1. Clone the Repository

```powershell
git clone https://github.com/amr-24643/IntelliDocs.git

cd IntelliDocs
```

### 2. Backend Setup

Open PowerShell in the project directory.

```powershell
cd backend

python -m venv .venv

.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

Create the environment file:

```powershell
Copy-Item .env.example .env
```

Open `backend/.env` in VS Code and configure your Gemini API key and application settings.

Example:

```env
GEMINI_API_KEY=your_google_api_key
GEMINI_MODEL=your_supported_gemini_model
DATABASE_URL=sqlite:///./intellidocs.db
ACCESS_TOKEN_EXPIRE_MINUTES=60
CHROMA_PERSIST_DIRECTORY=./storage/chroma
UPLOAD_DIRECTORY=./storage/uploads
MAX_UPLOAD_SIZE_MB=20
FRONTEND_URL=http://localhost:5173
```

Use a unique, secure application secret if required by your configuration.

**Important:** Never commit your actual `.env` file or API key to GitHub.

Start the backend:

```powershell
python -m uvicorn app.main:app --reload
```

Backend URLs:

- API: http://127.0.0.1:8000
- API Documentation: http://127.0.0.1:8000/docs
- Health Check: http://127.0.0.1:8000/health

### 3. Frontend Setup

Open a second terminal from the project directory.

```powershell
cd frontend

npm install

npm run dev
```

Open the application:

http://localhost:5173

---

## Docker Setup

IntelliDocs also includes Docker configuration for running the application with PostgreSQL.

Before starting Docker Compose:

1. Make sure Docker Desktop is running.
2. Configure the environment variables required by `docker-compose.yml`.
3. Set a secure database password and application secret.
4. Configure your Gemini API key.

Then run:

```powershell
docker compose up --build
```

To stop the containers:

```powershell
docker compose down
```

The configured Docker volumes are used to preserve application data.

---

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Register a user |
| POST | `/api/auth/login` | User login |
| GET | `/api/auth/me` | Get current user |
| POST | `/api/documents/upload` | Upload a PDF |
| GET | `/api/documents/` | List documents |
| GET | `/api/documents/{document_id}` | Get document details |
| DELETE | `/api/documents/{document_id}` | Delete a document |
| POST | `/api/documents/{document_id}/summary` | Generate a summary |
| POST | `/api/documents/{document_id}/chat` | Chat with a document |
| GET | `/api/documents/{document_id}/conversations` | Get conversations |
| GET | `/api/conversations/{conversation_id}` | Get conversation details |
| DELETE | `/api/conversations/{conversation_id}` | Delete a conversation |
| POST | `/api/compare` | Compare two PDFs |
| GET | `/health` | Check backend health |

---

## Testing

### Backend Tests

Run from the backend directory:

```powershell
python -m pytest
```

### Frontend Build

Run from the frontend directory:

```powershell
npm run build
```

### Frontend Lint

```powershell
npm run lint
```

External Gemini API requests should be tested separately using valid credentials. Unit tests should mock external provider calls where appropriate.

---

## Security

The application includes several security measures:

- JWT-based authentication for protected API endpoints.
- Password hashing and verification.
- User-specific document access controls.
- PDF file type, signature, and size validation.
- Safe server-generated filenames.
- Environment-based API credentials and configuration.
- Git ignore rules for sensitive files and local development data.

---

## Current Project Status

**Status: Active Development**

The core application workflows have been implemented:

- User registration and authentication.
- PDF upload and text extraction.
- AI-powered document summarization.
- RAG-based document question answering.
- Vector storage and information retrieval.
- Document comparison.
- Conversation history and document management.

Further AI provider verification, end-to-end testing, and deployment testing are ongoing.

---

## Future Improvements

- Deploy the application on AWS.
- Implement CI/CD using GitHub Actions or Jenkins.
- Improve production deployment with Docker.
- Add application monitoring and logging.
- Explore OCR support for scanned documents.
- Improve scalability and performance.
- Expand support for additional document formats.

---

## Author

**Amrutha I H**

MCA Student | Cloud Computing and DevOps

GitHub: [amr-24643](https://github.com/amr-24643)

Project Repository: [IntelliDocs](https://github.com/amr-24643/IntelliDocs)

---

*IntelliDocs – Understand documents. Find answers. Work smarter with AI.*