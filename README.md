# IntelliDocs – AI-Powered PDF Assistant

IntelliDocs is an AI-powered document assistant that helps users understand and work with PDF documents. Users can upload PDFs, generate summaries, ask questions about document content, and compare two documents.

The application uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from uploaded documents and generate context-based answers with page references.

## Features

- **PDF Upload:** Upload and manage PDF documents.
- **AI Summarization:** Generate summaries of uploaded documents.
- **Document Chat:** Ask questions and receive answers based on document content.
- **Source References:** View relevant page references for answers.
- **Document Comparison:** Compare two PDFs to identify similarities and differences.
- **User Authentication:** Register, log in, and access user-specific documents.
- **Conversation History:** Access and manage previous document conversations.
- **Secure Document Management:** Users can access and delete their own documents.

## Technology Stack

| Area | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| UI and Routing | CSS, React Router, Lucide |
| API Communication | Axios |
| Backend | Python, FastAPI, Pydantic |
| Database | SQLite, PostgreSQL |
| PDF Processing | PyMuPDF |
| Embeddings | Sentence Transformers |
| Vector Database | ChromaDB |
| AI Model | Google Gemini API |
| Authentication | JWT, Password Hashing |
| Containerization | Docker, Docker Compose |

## Project Architecture

IntelliDocs follows a document-processing and RAG-based architecture.

1. The user uploads a PDF through the React frontend.
2. FastAPI validates the uploaded file.
3. PyMuPDF extracts text and page information.
4. The extracted text is divided into smaller chunks.
5. Sentence Transformers converts the chunks into numerical embeddings.
6. ChromaDB stores the embeddings with document and page information.
7. When a user asks a question, relevant chunks are retrieved.
8. Gemini generates an answer using the retrieved document content.
9. The application returns the answer with relevant source references.

## Project Structure

```text
IntelliDocs/
│
├──