# Blanket Run — Deployment Guide

## 1. Local Development Deployment (No AWS Account Needed)

### Option 1A: Local SQLite Adapter (Fastest)
```powershell
python -m venv backend\.venv
backend\.venv\Scripts\pip.exe install -r backend\requirements.txt
backend\.venv\Scripts\python.exe -m uvicorn backend.local_server:app --host 127.0.0.1 --port 8000
```

### Option 1B: Local AWS Open-Source Stack (LocalStack / Moto + Boto3 + Lambda Router)
Run real `boto3` DynamoDB (`TransactWriteItems`), S3 (AES256 encrypted uploads + presigned URLs), and SNS notifications locally on `http://127.0.0.1:4566`:

- **With Docker + LocalStack (`docker-compose.yml`):**
  ```powershell
  docker compose up -d
  ```
- **Or Pure Python (no Docker required via `moto[server]`):**
  ```powershell
  backend\.venv\Scripts\pip.exe install -r backend\requirements-dev.txt
  backend\.venv\Scripts\moto_server.exe -H 127.0.0.1 -p 4566
  ```

Bootstrap the 8 DynamoDB tables, S3 bucket, SNS topic, and sample data:
```powershell
$env:AWS_ENDPOINT_URL = "http://127.0.0.1:4566"
$env:STORAGE_BACKEND = "aws"
$env:UPLOAD_MODE = "s3"
$env:NOTIFICATION_MODE = "aws"
backend\.venv\Scripts\python.exe infrastructure\bootstrap_local_aws.py
```

Invoke the AWS Lambda handler directly:
```powershell
backend\.venv\Scripts\python.exe backend\lambda_local_invoke.py GET /api/public/stats
```

### Frontend (React + Vite + Tailwind CSS)
```powershell
cd frontend
npm install
npm run dev
```
Open `http://127.0.0.1:5173`. Vite proxies `/api/*` requests directly to `http://127.0.0.1:8000`.

---

## 2. Production AWS Deployment (Lambda + API Gateway + Amplify)

### A. Backend, DynamoDB, Cognito, S3, SNS & Optional Amplify (SAM / CloudFormation)
The SAM template [infrastructure/template.yaml](../infrastructure/template.yaml) provisions the entire stack and optionally deploys **AWS Amplify Hosting** (`AWS::Amplify::App` + `AWS::Amplify::Branch`) when `GitHubAccessToken` is supplied:

```bash
sam build --template-file infrastructure/template.yaml
sam deploy --stack-name blanket-run-prod \
  --parameter-overrides EnvironmentName=prod CorsAllowedOrigin=https://main.your-amplify-domain.amplifyapp.com \
  --capabilities CAPABILITY_IAM CAPABILITY_AUTO_EXPAND
```
Note the `ApiEndpoint` output URL from CloudFormation.

### B. Frontend Hosting (AWS Amplify Hosting via `amplify.yml`)
This repository includes a monorepo root [amplify.yml](../amplify.yml) preconfigured for `appRoot: frontend`:
1. Push the repository to GitHub (confirm `.env` and `backend/local_data` are gitignored).
2. Open **AWS Amplify Console** → **Create new app** → **Host web app** (or supply `GitHubAccessToken` to SAM to provision `BlanketRunAmplifyApp` automatically).
3. Connect the GitHub repository (`main` branch). Amplify detects `amplify.yml` automatically.
4. Add environment variable in Amplify:
   - `VITE_API_BASE_URL` = `<ApiEndpoint from SAM deploy>`
5. Deploy and update `CorsAllowedOrigin` in SAM to match your `https://main.<app-id>.amplifyapp.com` URL.
