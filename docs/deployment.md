# Blanket Run — Deployment Guide

## 1. Local Development Deployment

### Backend (FastAPI Local Gateway + Lambda Handlers)
```powershell
python -m venv backend\.venv
backend\.venv\Scripts\pip.exe install -r backend\requirements.txt
backend\.venv\Scripts\python.exe -m uvicorn backend.local_server:app --host 127.0.0.1 --port 8000
```
By default (`STORAGE_BACKEND=local`), the backend stores data in `backend/local_data/blanket_run.db` and automatically seeds sample demo records when the database is empty.

### Frontend (React + Vite + Tailwind CSS)
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`. Vite proxies `/api/*` requests directly to `http://127.0.0.1:8000`.

---

## 2. Production AWS Deployment

### A. Backend & Cloud Resources (SAM)
```bash
sam build --template-file infrastructure/template.yaml
sam deploy --stack-name blanket-run-prod \
  --parameter-overrides EnvironmentName=prod CorsAllowedOrigin=https://main.your-amplify-domain.amplifyapp.com \
  --capabilities CAPABILITY_IAM
```
Note the `ApiEndpoint` output URL from CloudFormation.

### B. Frontend Hosting (AWS Amplify Hosting)
1. Push the repository to GitHub (confirm `.env` and `backend/local_data` are gitignored).
2. Open **AWS Amplify Console** → **Create new app** → **Host web app**.
3. Connect your repository and set the app root directory to `frontend`.
4. Set build settings:
   - Build command: `npm ci && npm run build`
   - Output directory: `dist`
5. Add environment variable in Amplify:
   - `VITE_API_BASE_URL` = `<ApiEndpoint from SAM deploy>`
6. Deploy and update `CorsAllowedOrigin` in SAM to match your Amplify URL.
