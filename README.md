# IntelliDocs – AI-Powered PDF Assistant

IntelliDocs is an AI-powered document assistant that helps users understand and interact with PDF documents. It allows users to upload PDFs, generate summaries, ask questions, retrieve relevant information, and compare documents through an intelligent web application.

## Key Features

- **PDF Upload:** Upload and manage PDF documents securely.
- **AI Summarization:** Generate concise summaries of lengthy documents.
- **Chat with PDFs:** Ask questions in natural language and receive context-aware answers.
- **RAG-Based Retrieval:** Retrieve relevant document content using embeddings and vector search.
- **Page References:** Get answers grounded in document content with relevant page references.
- **PDF Comparison:** Compare two documents and identify important similarities and differences.
- **User Authentication:** Secure registration, login and user-specific document access.
- **Conversation History:** Access and manage previous document conversations.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| Database | SQLite, PostgreSQL configuration |
| AI Integration | Google Gemini API |
| PDF Processing | PyMuPDF |
| Embeddings | Sentence Transformers |
| Vector Database | ChromaDB |
| Authentication | JWT |
| Containerization | Docker, Docker Compose |

## Application Architecture

1. Users register and log in.
2. Users upload PDF documents through the React frontend.
3. FastAPI validates and extracts text from uploaded PDFs.
4. Extracted text is divided into smaller chunks.
5. Sentence Transformers generate embeddings for the document chunks.
6. ChromaDB stores and retrieves relevant document content.
7. Gemini uses the retrieved context to generate summaries and answers.
8. Users can view responses, page references and previous conversations.

## Project Structure

```text
IntelliDocs/
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── models.py
│   │   ├── database.py
│   │   └── main.py
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   ├── package.json
│   └── index.html
├── docker-compose.yml
├── PROJECT_PROGRESS.md
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js and npm
- Google Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/amr-24643/IntelliDocs.git
cd IntelliDocs
```

### 2. Set Up the Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create your environment file:

```powershell
Copy-Item .env.example .env
```

Open `backend/.env` and configure your Gemini API key, a currently supported Gemini model, and the application settings.

Never commit your actual `.env` file or API key.

Start the backend:

```powershell
python -m uvicorn app.main:app --reload
```

Backend API: `http://127.0.0.1:8000`

API documentation: `http://127.0.0.1:8000/docs`

### 3. Set Up the Frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend: `http://localhost:5173`

## Running Tests

From the backend directory:

```powershell
python -m pytest
```

To build the frontend:

```powershell
cd frontend
npm run build
```

## Security

- JWT-based authentication.
- User-specific document access controls.
- PDF file validation and upload size restrictions.
- Environment-based configuration for API credentials.
- Sensitive files and local storage excluded through `.gitignore`.

## Current Project Status

**Status: Active Development**

The core document upload, processing, authentication, summarization, RAG-based chat, document comparison and conversation management workflows have been implemented. Further integration testing and deployment work are ongoing.

## Future Improvements

- Cloud deployment on AWS.
- CI/CD automation.
- Docker-based production deployment.
- Improved monitoring and logging.
- Additional document formats and OCR support.

## Author

**Amrutha I H**

MCA Student | Cloud Computing and DevOps

GitHub: [amr-24643](https://github.com/amr-24643)

---

**IntelliDocs – Understand your documents. Get answers intelligently.**
