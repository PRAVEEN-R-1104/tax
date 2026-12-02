# TAX-SHIELD
Screenshot-inspired React/TypeScript frontend and FastAPI backend. Three screens: research chat, document library, API configuration. Local SQLite passage persistence, PDF extraction, BM25 + TF-IDF retrieval with reciprocal rank fusion, source/page citations. No LLM, embedding model, ChromaDB, verified tax-period filtering, authentication or public deployment. Not professional tax advice. Do not upload sensitive documents; intended for local use only.

## Windows PowerShell
Open this folder in VS Code. Install Python 3.12 and Node.js 20+ first.

Terminal 1:
```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```
Terminal 2 (from project root):
```powershell
cd frontend
npm install
npm run dev
```
Website: http://localhost:5173
Swagger: http://localhost:8000/docs
Health: http://localhost:8000/health
Upload a searchable PDF in Document library, then ask a question in Research chat.

## GitHub
Create a repository named TAX-SHIELD, then upload the extracted contents of this folder. Do not upload local databases, private PDFs, credentials or dependency folders. GitHub source hosting is not live application hosting.
