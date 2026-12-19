<div align="center">

<img src="frontend/public/favicon.svg" alt="Blanket Run Logo" width="84" height="84" />

# 🧥 Blanket Run

### **Donate Warmth. Deliver Hope.**

*A production-quality winter donation, intelligent matching, and relief logistics platform built for **WeMakeDevs AWS Winter Hacks 2026**.*

<p>
  <img src="https://img.shields.io/badge/WeMakeDevs-AWS%20Winter%20Hacks%202026-EA580C?style=for-the-badge&logo=amazonaws&logoColor=white" alt="WeMakeDevs AWS Winter Hacks 2026" />
  <img src="https://img.shields.io/badge/Tests-5%20Passed-10B981?style=for-the-badge&logo=pytest&logoColor=white" alt="Tests 5 Passed" />
  <img src="https://img.shields.io/badge/Region-ap--south--1%20%7C%20us--east--1-0F1F38?style=for-the-badge" alt="AWS Region" />
</p>

<p>
  <img src="https://img.shields.io/badge/React%2018-20232A?style=flat-square&logo=react&logoColor=61DAFB" alt="React" />
  <img src="https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript" />
  <img src="https://img.shields.io/badge/Vite-646CFF?style=flat-square&logo=vite&logoColor=white" alt="Vite" />
  <img src="https://img.shields.io/badge/Tailwind%20CSS-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white" alt="Tailwind CSS" />
  <img src="https://img.shields.io/badge/Python%203.12-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/AWS%20Lambda-FF9900?style=flat-square&logo=awslambda&logoColor=white" alt="AWS Lambda" />
  <img src="https://img.shields.io/badge/Amazon%20DynamoDB-4053D6?style=flat-square&logo=amazondynamodb&logoColor=white" alt="Amazon DynamoDB" />
  <img src="https://img.shields.io/badge/Amazon%20Cognito-DD344C?style=flat-square&logo=amazonaws&logoColor=white" alt="Amazon Cognito" />
  <img src="https://img.shields.io/badge/Amazon%20S3-569A31?style=flat-square&logo=amazons3&logoColor=white" alt="Amazon S3" />
  <img src="https://img.shields.io/badge/Amazon%20SNS-FF4F8B?style=flat-square&logo=amazonaws&logoColor=white" alt="Amazon SNS" />
  <img src="https://img.shields.io/badge/AWS%20Amplify-FF9900?style=flat-square&logo=awsamplify&logoColor=white" alt="AWS Amplify" />
  <img src="https://img.shields.io/badge/LocalStack%20%26%20Moto-0F1F38?style=flat-square&logo=docker&logoColor=white" alt="LocalStack & Moto" />
</p>

<br />

<img src="frontend/public/hero-winter-donation.svg" alt="Blanket Run Hero Illustration" width="760" />

</div>

---

## ❄️ Problem Statement

During severe winter cold snaps, community donors often want to give unused blankets, insulated jackets, and sweaters—yet items frequently arrive at already-overstocked locations while emergency shelters face acute shortages. Without **real-time inventory matching**, **atomic allocation**, **privacy-preserving pickup coordination**, and **delivery confirmation**, winter relief remains fragmented and difficult to track.

## 🔥 Proposed Solution

**Blanket Run** connects **Donors**, **Shelters / NGOs**, **Volunteers**, and **Platform Administrators** inside one unified serverless platform:

- 🎁 **Donors** register winter supplies with optional photos, browse urgent shelter needs, and track every item through a 6-stage lifecycle.
- 🏠 **Shelters & NGOs** publish winter requests ranked by urgency (`Critical`, `High`, `Medium`, `Low`), monitor incoming matches, and confirm physical receipt.
- 🚚 **Volunteers** view nearby unclaimed pickups (with private addresses & phone numbers masked until accepted), claim tasks atomically, update `Collected → In Transit → Delivered`, and upload photo proof.
- 🛡️ **Administrators** verify NGO/shelter accounts, monitor live database analytics, execute global matching, assign volunteers, inspect audit trails, and suspend fraudulent users.

> [!IMPORTANT]
> **Dual-Mode Architecture (Zero-Friction Hackathon Execution):** The exact same Python AWS Lambda router (`backend/functions/router.py`) and `boto3` services run seamlessly across:
> 1. **Local Open-Source AWS Stack** (`STORAGE_BACKEND=aws`, `UPLOAD_MODE=s3`, `NOTIFICATION_MODE=aws` connected to `moto_server` or **LocalStack** at `http://127.0.0.1:4566`)
> 2. **Zero-Dependency SQLite Adapter** (`STORAGE_BACKEND=local`)
> 3. **Production AWS Cloud** via SAM (`infrastructure/template.yaml`) + Amplify Hosting (`amplify.yml`)

---

## 🏗️ Cloud Architecture

```mermaid
flowchart TB
    UI["⚛️ React + TypeScript + Vite<br/>(AWS Amplify Hosting · amplify.yml)"]
    COG["🔐 Amazon Cognito<br/>(User Pool & RBAC Groups)"]
    APIGW["🌐 Amazon API Gateway<br/>(REST Proxy + CORS)"]
    LAMBDA["⚡ AWS Lambda (Python 3.12)<br/>(backend/functions/router.py)"]
    DDB[("🗄️ Amazon DynamoDB<br/>8 Tables · GSIs · TransactWriteItems")]
    S3[("📦 Amazon S3<br/>Private AES-256 Media + Presigned URLs")]
    SNS["📣 Amazon SNS<br/>(Match & Delivery Event Alerts)"]
    CW["📊 Amazon CloudWatch<br/>(Structured JSON Logs & Latency)"]

    UI -->|"HTTPS + Bearer JWT"| APIGW
    UI -.->|"Auth / Token"| COG
    APIGW --> LAMBDA
    LAMBDA -->|"Verify RS256 JWKS"| COG
    LAMBDA -->|"Atomic Transactions"| DDB
    LAMBDA -->|"PutObject / Signed URL"| S3
    LAMBDA -->|"Publish Events"| SNS
    LAMBDA -->|"JSON Logs"| CW

    style UI fill:#EAF4FB,stroke:#1D3557,stroke-width:2px,color:#0F1F38
    style COG fill:#FFF7ED,stroke:#EA580C,stroke-width:2px,color:#0F1F38
    style APIGW fill:#0F1F38,stroke:#A8D0E6,stroke-width:2px,color:#FFFFFF
    style LAMBDA fill:#EA580C,stroke:#0F1F38,stroke-width:2px,color:#FFFFFF
    style DDB fill:#1D3557,stroke:#A8D0E6,stroke-width:2px,color:#FFFFFF
    style S3 fill:#162B4D,stroke:#A8D0E6,stroke-width:2px,color:#FFFFFF
    style SNS fill:#FFF7ED,stroke:#EA580C,stroke-width:2px,color:#0F1F38
    style CW fill:#EAF4FB,stroke:#1D3557,stroke-width:2px,color:#0F1F38
```

<details>
<summary>📐 Classic Flow Summary (Click to Expand)</summary>

```text
React Frontend (AWS Amplify Hosting)
      │
      ▼  [Cognito JWT Auth]
API Gateway
      │
      ▼
AWS Lambda (Python 3.12) ──► Amazon S3 (Donation & Proof Images)
      │                  ──► Amazon SNS (Match & Delivery Alerts)
      │                  ──► Amazon CloudWatch (JSON Logs)
      ▼
Amazon DynamoDB (Atomic TransactWriteItems + GSIs)
```

</details>

---

## 🧠 Smart Donation Matching Engine

Implemented in [`backend/services/matching_service.py`](backend/services/matching_service.py), the matching engine guarantees **zero double-allocation** and supports **partial matching**:

```mermaid
flowchart LR
    A["Pending<br/>Donation Registered"] --> B["Matched<br/>Atomic Qty Allocated"]
    B --> C["Pickup Assigned<br/>Volunteer Claimed"]
    C --> D["Collected<br/>Picked Up from Donor"]
    D --> E["In Transit<br/>En Route to Shelter"]
    E --> F["Delivered<br/>Confirmed by Shelter"]

    style A fill:#F1F5F9,stroke:#64748B,color:#0F1F38
    style B fill:#EAF4FB,stroke:#1D3557,color:#0F1F38
    style C fill:#E0E7FF,stroke:#3730A3,color:#0F1F38
    style D fill:#E0F2FE,stroke:#0369A1,color:#0F1F38
    style E fill:#FFF7ED,stroke:#EA580C,color:#9A3412
    style F fill:#ECFDF5,stroke:#059669,color:#065F46
```

### Matching Criteria & Example
1. **Exact Category Match:** `Blankets`, `Jackets`, `Sweaters`, `Winter clothing`, or `Other winter essentials`.
2. **Urgency & Shelter Verification Priority:** `Critical (4)` > `High (3)` > `Medium (2)` > `Low (1)`, with priority boost for Admin-verified NGOs.
3. **Location Proximity Scoring:** Exact city match (`+30` score) or shared region tokens (`+15` score) ranked ahead of distant pickups.
4. **Atomic Partial Allocation:**
   - *Shelter A requests `20` blankets; Donor A offers `15` blankets; Donor B offers `10` blankets.*
   - **Result:** Donor A allocates `15` (`0` left) · Donor B allocates `5` (`5` remaining for next shelter) · Shelter A reaches `0` remaining (`Matched`).
   - Protected by DynamoDB `TransactWriteItems` conditional updates (`available_quantity >= allocated_quantity`).

---

## 🛠️ Technology Stack & AWS Services

| Layer | Technologies | Purpose in Blanket Run |
| :--- | :--- | :--- |
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS, React Router, React Hook Form, Recharts, Lucide React | Responsive UI across 34 pages, live charts, form validation, tracking timelines |
| **Backend** | Python 3.12, Boto3, Pydantic, PyJWT (`RS256` & `HS256`), FastAPI + Uvicorn (local adapter) | Stateless Lambda handlers, input sanitization, RBAC middleware |
| **Auth** | **Amazon Cognito** (`AUTH_MODE=cognito` / local HS256 fallback) | Role-scoped JWT authentication (`donor`, `shelter`, `volunteer`, `admin`) |
| **API & Compute** | **Amazon API Gateway** + **AWS Lambda** | REST endpoints with CORS, structured CloudWatch JSON logging, pagination |
| **Database** | **Amazon DynamoDB** (`dynamodb_adapter.py`) + Local SQLite adapter | 8 tables with GSIs, `TransactWriteItems`, conditional atomic locks |
| **Storage** | **Amazon S3** (`s3_service.py`) | Private AES-256 encrypted bucket with magic-byte checks & presigned URLs |
| **Alerts** | **Amazon SNS** (`notification_service.py`) | In-app Notification Center + external SNS topic event publishing |
| **Hosting & IaC** | **AWS Amplify** (`amplify.yml`) + **AWS SAM** (`infrastructure/template.yaml`) + **LocalStack** | Single-command infrastructure & monorepo frontend deployment |

---

## 👥 Four Role Portals & Complete Pages (34 Routes)

| Portal | Routes & Implemented Capabilities |
| :--- | :--- |
| 🌐 **Public (7)** | `/` Landing (`Share Warmth. Change Lives.`), `/about`, `/how-it-works`, `/impact` (Live Recharts), `/login`, `/register`, `/contact` |
| 🎁 **Donor (7)** | `/donor` Dashboard, `/donor/donate` Create Donation + Photo Upload, `/donor/donations` My Donations, `/donor/requests` Open Shelter Needs, `/donor/donations/:donationId`, `/donor/tracking`, `/donor/profile` |
| 🏠 **Shelter / NGO (6)** | `/shelter` Dashboard, `/shelter/requests/new` Create Request, `/shelter/requests` My Requests, `/shelter/matches` Matched Donations, `/shelter/confirmations` Confirm Receipt, `/shelter/profile` |
| 🚚 **Volunteer (6)** | `/volunteer` Dashboard, `/volunteer/tasks` Sanitized Available Pickups, `/volunteer/assignments` Authorized Contacts & Pickup Update, `/volunteer/tracking` Delivery & Photo Proof, `/volunteer/completed`, `/volunteer/profile` |
| 🛡️ **Admin (8)** | `/admin` Dashboard & Global Matcher, `/admin/users` Suspend/Reactivate, `/admin/shelters` Verify NGOs, `/admin/donations`, `/admin/requests`, `/admin/volunteers` Direct Assignment, `/admin/deliveries`, `/admin/reports` CSV Export, Inquiries & Audit Logs |

---

## 🔒 Security & Privacy Controls

- **Strict RBAC & Suspension Enforcement:** Every protected handler validates the Bearer JWT and re-verifies `account_status == "active"` in the database—suspended users are blocked immediately (`403 Forbidden`). Public registration blocks `admin` creation.
- **Contact Privacy Protection:** Public APIs (`/api/public/stats`, `/api/requests/open`, `/api/donations/available`) and unclaimed volunteer tasks (`/api/volunteer/tasks`) strip phone numbers, emails, and exact street addresses. Contact details unlock strictly in `/api/volunteer/assignments` after a volunteer atomically claims that task.
- **Atomic Concurrency Guards:** Prevents double-allocating donations and prevents two volunteers from claiming the same pickup (`409 Conflict`).
- **Validated Media Uploads:** Enforces `image/jpeg`, `image/png`, `image/webp` MIME + file-signature magic-byte verification (≤ 5 MB) stored in a private S3 bucket (`BlockPublicAcls: true`, `AES256`).
- **Audit Logging:** Admin user suspensions, shelter verifications, cancellations, volunteer assignments, and global matching runs are logged to `AuditLogs`.

---

## 📁 Project Structure

```text
d:\aws\
├── frontend/                          # React + TypeScript + Vite + Tailwind CSS UI
│   ├── public/                        # Custom favicon.svg & hero-winter-donation.svg
│   └── src/
│       ├── components/                # BrandLogo, StatusBadge, TrackingTimeline, NotificationBell, ImageUploader, ProfileForm
│       ├── context/                   # AuthContext (JWT session & role state)
│       ├── hooks/                     # useNotifications polling hook
│       ├── layouts/                   # PublicLayout & DashboardLayout
│       ├── pages/                     # public/ (7), donor/ (7), shelter/ (6), volunteer/ (6), admin/ (8)
│       ├── services/                  # Typed REST client (api.ts)
│       ├── types/                     # Domain TypeScript interfaces
│       └── utils/                     # Formatters & CSV report exporter
├── backend/                           # Python AWS Lambda handlers & dual-mode services
│   ├── functions/                     # router, auth, donations, requests, matching, volunteers, admin, notifications, public
│   ├── models/                        # Pydantic schemas & domain validation
│   ├── services/                      # dynamodb_adapter, local_db_adapter, auth, matching, notification, s3, seed
│   ├── utils/                         # config (.env + env vars), CloudWatch JSON logger, CORS responses, security
│   ├── lambda_local_invoke.py         # Direct AWS Lambda event CLI invoker
│   ├── local_server.py                # FastAPI API Gateway adapter for local dev
│   ├── requirements.txt               # Core dependencies
│   ├── requirements-lambda.txt        # Minimal Linux Lambda dependencies
│   └── requirements-dev.txt           # Includes moto[server] for local AWS emulation
├── infrastructure/
│   ├── template.yaml                  # AWS SAM template (Cognito, 8 DynamoDB tables, S3, SNS, API Gateway, Lambda, Amplify)
│   ├── bootstrap_local_aws.py         # Initializes tables, bucket, SNS topic & demo data on local AWS endpoint
│   ├── iam/lambda-least-privilege-policy.json
│   ├── dynamodb/tables-schema.json
│   └── cognito/user-pool-config.json
├── docs/                              # architecture.md, api-documentation.md, aws-setup.md, deployment.md
├── tests/                             # test_workflows.py (SQLite/API) & test_aws_dynamodb_integration.py (Boto3 AWS)
├── amplify.yml                        # AWS Amplify Hosting monorepo build spec
├── docker-compose.yml                 # LocalStack open-source stack (port 4566)
├── .env.example                       # Environment variables template
├── .samignore
└── README.md
```

---

## ⚙️ Environment Variables

Copy [`.env.example`](.env.example) to `.env` (gitignored automatically):

| Variable | Default | Description |
| :--- | :--- | :--- |
| `STORAGE_BACKEND` | `local` | `local` (SQLite) or `aws` (DynamoDB via `boto3`) |
| `AUTH_MODE` | `local` | `local` (HS256 JWT) or `cognito` (Cognito JWKS RS256) |
| `NOTIFICATION_MODE` | `local` | `local` or `aws` (Amazon SNS publish) |
| `UPLOAD_MODE` | `local` | `local` or `s3` (Amazon S3 encrypted uploads) |
| `AWS_REGION` | `ap-south-1` | Target AWS deployment region |
| `AWS_ENDPOINT_URL` | `""` | Set to `http://127.0.0.1:4566` for LocalStack or `moto_server` |
| `DYNAMODB_TABLE_PREFIX` | `blanket-run-dev` | Table prefix for all 8 DynamoDB tables |
| `COGNITO_USER_POOL_ID` | `""` | Cognito User Pool ID |
| `COGNITO_APP_CLIENT_ID` | `""` | Cognito App Client ID |
| `SNS_TOPIC_ARN` | `""` | Amazon SNS Topic ARN |
| `S3_BUCKET_NAME` | `""` | Private Amazon S3 bucket name |
| `AUTO_SEED_DEMO` | `true` | Seeds clearly labeled hackathon demo data when database is empty |

---

## 🚀 Getting Started

### Option 1: Local AWS Open-Source Stack (Real `boto3` DynamoDB + S3 + SNS, No AWS Account Needed)

```powershell
# 1. Install backend & local AWS emulator dependencies
python -m venv backend\.venv
backend\.venv\Scripts\pip.exe install -r backend\requirements-dev.txt

# 2. Start Local AWS Endpoint (pure-Python moto_server, or use `docker compose up -d` for LocalStack)
backend\.venv\Scripts\moto_server.exe -H 127.0.0.1 -p 4566
```

In a second terminal, bootstrap the 8 DynamoDB tables, S3 bucket, SNS topic, and start the Lambda API gateway:
```powershell
Copy-Item .env.example .env
# Set STORAGE_BACKEND=aws, UPLOAD_MODE=s3, NOTIFICATION_MODE=aws, AWS_ENDPOINT_URL=http://127.0.0.1:4566 in .env
backend\.venv\Scripts\python.exe infrastructure\bootstrap_local_aws.py
backend\.venv\Scripts\python.exe -m uvicorn backend.local_server:app --host 127.0.0.1 --port 8000
```

In a third terminal, launch the frontend:
```powershell
cd frontend
npm install
npm run dev
```

Open **http://127.0.0.1:5173/**.

> [!TIP]
> **Quick Local Mode (No Emulator Required):** Leave `.env` defaults (`STORAGE_BACKEND=local`) and run `uvicorn backend.local_server:app` + `npm run dev` to run the entire app immediately against SQLite atomic transactions.

---

### Option 2: Live AWS Cloud Deployment (SAM + Amplify Hosting)

1. Deploy backend infrastructure ([template.yaml](infrastructure/template.yaml)):
   ```bash
   sam build --template-file infrastructure/template.yaml
   sam deploy --guided --stack-name blanket-run-prod --capabilities CAPABILITY_IAM CAPABILITY_AUTO_EXPAND
   ```
2. Connect this repository in **AWS Amplify Hosting** — [`amplify.yml`](amplify.yml) builds `frontend/` automatically — and set `VITE_API_BASE_URL` to your `ApiEndpoint` output.
3. Full walkthroughs are in [`docs/aws-setup.md`](docs/aws-setup.md) and [`docs/deployment.md`](docs/deployment.md).

---

## 🔑 Sample Hackathon Demo Accounts

Click any **Quick Access** button on `/login`, or sign in manually:

| Role | Email | Password |
| :--- | :--- | :--- |
| 🎁 **Donor** | `donor@blanketrun.org` | `Warmth2026!` |
| 🏠 **Shelter (Verified)** | `shelter@blanketrun.org` | `Warmth2026!` |
| 🚚 **Volunteer** | `volunteer@blanketrun.org` | `Warmth2026!` |
| 🛡️ **Admin** | `admin@blanketrun.org` | `AdminWarmth2026!` |

---

## ✅ Automated Testing & Verification

Run the full test suite covering security/RBAC guards, partial matching math, atomic duplicate-claim prevention, S3 uploads, SNS publishing, and DynamoDB `TransactWriteItems`:

```powershell
d:\aws\backend\.venv\Scripts\pytest.exe -v tests\
```

**Latest Observed Result:** `5 passed` (`tests/test_aws_dynamodb_integration.py` + `tests/test_workflows.py`).

Invoke the AWS Lambda handler directly:
```powershell
d:\aws\backend\.venv\Scripts\python.exe backend\lambda_local_invoke.py GET /api/public/health
```

---

## 📚 Documentation

- 🏛️ [System Architecture](docs/architecture.md)
- 📡 [REST API Documentation](docs/api-documentation.md)
- ☁️ [AWS Setup Guide](docs/aws-setup.md)
- 🚢 [Deployment Guide](docs/deployment.md)

## 🌱 Future Enhancements

- 📱 SMS alerts via Amazon SNS / Pinpoint for severe cold-snap emergencies
- 🗺️ Radius-based volunteer route optimization via Amazon Location Service
- 🔁 Recurring winter clothing drives for universities and corporate partners

---

<div align="center">

**Built with ❤️ for WeMakeDevs AWS Winter Hacks 2026**  
*Blanket Run — Donate Warmth. Deliver Hope.*

</div>
