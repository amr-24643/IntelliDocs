# IntelliDocs Project Audit

## Implemented
- FastAPI endpoints for registration, login, current user, PDF upload/list/detail/delete, summary, document chat, conversation list/detail/delete, comparison, and health.
- React routes and API calls cover registration/login, document library/upload/analysis, summary, chat, saved latest conversation, deletion, and comparison. `/api/auth/me` exists but the UI uses the user returned by login/registration.
- PDF type/signature/size validation and PyMuPDF extraction; upload reads are bounded to the configured size plus one byte.
- Gemini-backed summary, RAG answer, and comparison services. Structured AI responses are validated; malformed output returns an explicit service error.
- Sentence Transformer `all-MiniLM-L6-v2` embeddings, persistent Chroma collections scoped to document and user, similarity-filtered retrieval, and page references from extracted PDF pages.
- SQLAlchemy models support users, documents, conversations, and messages. Document/conversation API authorization is scoped to the current user.
- JWT authentication and password hashing use bcrypt-SHA256 for new passwords while still verifying prior bcrypt hashes. JWT signing secrets must be at least 32 characters when configured.
- Local SQLite configuration and Docker PostgreSQL configuration; Compose requires explicit JWT and PostgreSQL passwords, verifies backend/database readiness, and routes frontend `/api/` requests to the backend.
- `.gitignore` excludes environment files, virtual environments, uploaded storage, databases, and build outputs.

## Audit fixes
- Bounded upload reads before content validation to avoid reading arbitrarily large uploads into application memory.
- Switched new password hashes to bcrypt-SHA256 because bcrypt's 72-byte input limit conflicted with the 128-character API limit; legacy bcrypt verification remains enabled.
- Converts registration uniqueness races into HTTP 409 and malformed token subjects into HTTP 401.
- Supports passwords longer than bcrypt's native input limit without breaking verification of legacy bcrypt hashes.
- Clears React auth state when a request receives HTTP 401 and discards malformed/mismatched persisted local-storage sessions.
- Validates Gemini response field types; prevents malformed model output from becoming a server error. Gemini provider exception details are not returned to clients.
- Health now checks database connectivity. Compose waits for a healthy backend before starting the frontend.
- Fixed Compose PostgreSQL password propagation into the backend DSN and configured same-origin frontend API proxying for Vite development and Nginx deployment, including the 20 MB PDF upload limit.
- Uses the browser-generated multipart boundary for PDF uploads.

## Verification
- Backend: `pytest` — **19 passed**, 6 dependency deprecation warnings.
- Frontend: `npm run build` — **passed**; `npm run lint` — no errors, one `react/only-export-components` warning in `AuthContext.tsx`.
- Backend dependencies: `pip check` — **no broken requirements**; required FastAPI, SQLAlchemy, PyMuPDF, Gemini, Sentence Transformers, and Chroma imports passed.
- Docker Compose: `docker compose config` — **passed**, including verification that the configured PostgreSQL password is present in the backend DSN.
- Feature/API tests exercise authentication, ownership, bounded upload, PDF upload/extraction/history, summary/comparison route wiring with mocked AI, chat persistence/citations, deletion, and database health failure.
- A runtime smoke check successfully generated 384-dimensional embeddings and exercised persistent Chroma indexing, retrieval, deletion, and page references.

## Not verified / incomplete
- No `backend/.env` exists and `GEMINI_API_KEY` is not configured. Live Gemini requests, model quality, quota handling, and provider-side behavior have not been tested.
- Docker Desktop's Linux engine is unavailable in this environment. Containers were not built or run; PostgreSQL, container health checks, and Nginx proxy behavior are configuration-validated only.
- `backend/alembic/` has no migration files/configuration; startup currently creates tables with `Base.metadata.create_all()`.
- Frontend was build/lint tested but not exercised in a browser against running services. Docker/Nginx proxy behavior and the 20 MB request limit are configuration-validated only.
- Docker deployments need outbound access to download the Sentence Transformer model on first use unless the model cache is pre-populated.
- The dashboard search control is visual only; document search is not implemented.
- Bearer tokens remain in browser localStorage; production deployments should assess an HttpOnly-cookie/session design and add deployment-grade TLS, secret management, and request throttling.
