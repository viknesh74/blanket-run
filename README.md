# Blanket Run

**Donate Warmth. Deliver Hope.**

A winter donation and relief logistics platform connecting community donors, verified shelters/NGOs, volunteer drivers, and platform administrators. Built for **WeMakeDevs AWS Winter Hacks 2026**.

---

## Problem Statement

During severe winter cold snaps, generous citizens often have extra blankets, insulated jackets, and sweaters—yet donations frequently go to already-overstocked locations while high-need shelters remain short on critical warmth supplies. Without real-time inventory matching, pickup coordination, and confirmed handoffs, relief efforts remain fragmented and opaque.

## Proposed Solution

**Blanket Run** provides a structured, four-role platform featuring an atomic partial-matching engine, privacy-preserving volunteer dispatch, and verified shelter delivery confirmation:

- **Donors** register winter items with photos and pickup addresses, view urgent shelter requests, and track every allocated item from pickup to shelter confirmation.
- **Shelters / NGOs** publish winter supply requests by category and urgency, track incoming deliveries, and confirm physical receipt.
- **Volunteers** browse nearby matched tasks (with personal contact info masked until accepted), claim pickups atomically, update Collected → In Transit → Delivered statuses, and upload delivery proof photos.
- **Administrators** verify shelter accounts, monitor live database analytics, run global matching, assign volunteers, inspect audit trails, and suspend fraudulent users.

---

## Architecture Diagram

```
+-------------------------------------------------------------+
|                 React + TypeScript + Vite                   |
|           Tailwind CSS · Recharts · React Hook Form         |
|                    (AWS Amplify Hosting)                    |
+------------------------------+------------------------------+
                               | HTTPS + Bearer JWT
                               v
+-------------------+   +------+--------+   +-----------------+
|  Amazon Cognito   |<->|  API Gateway  |   |    Amazon S3    |
|  (Auth & Groups)  |   |   REST API    |   | (Private Media) |
+-------------------+   +------+--------+   +--------+--------+
                               |                     ^
                               v                     |
                        +------+--------+            |
                        |  AWS Lambda   |------------+
                        | (Python 3.12) |
                        +--+----+----+--+
                           |    |    |
         +-----------------+    |    +-----------------+
         v                      v                      v
+--------+--------+   +---------+-------+   +----------+-------+
| Amazon DynamoDB |   |   Amazon SNS    |   |Amazon CloudWatch |
| (Atomic Txns &  |   | (Match/Delivery |   | (Structured JSON |
|  GSIs)          |   |  Notifications) |   |  Logs & Metrics) |
+-----------------+   +-----------------+   +------------------+
```

> **Local Development Adapter:** When AWS credentials or resources are not configured (`STORAGE_BACKEND=local`), the exact same Python Lambda handlers (`backend/functions/router.py`) execute inside a local FastAPI gateway (`backend/local_server.py`) backed by SQLite atomic transactions, local PBKDF2/JWT authentication, and local validated image storage.

---

## Technology Stack

- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, React Router, React Hook Form, Recharts, Lucide React
- **Backend:** Python, AWS SDK (`boto3`), Pydantic, PyJWT, FastAPI + Uvicorn (local Lambda adapter)
- **AWS Cloud Services:**
  - **Amazon Cognito:** User authentication, password policies, and role groups (`donor`, `shelter`, `volunteer`, `admin`)
  - **AWS Lambda & API Gateway:** Stateless REST API handlers with RBAC guards and input validation
  - **Amazon DynamoDB:** 8 tables with GSIs and `TransactWriteItems` conditional writes preventing duplicate donation allocation
  - **Amazon SNS:** Event notifications on donations, matches, pickups, and confirmed deliveries
  - **Amazon S3:** Encrypted, private storage for donation photos and delivery proof images
  - **Amazon CloudWatch:** Structured JSON request, matching, and error logging
  - **AWS Amplify Hosting:** Frontend CI/CD hosting

---

## Project Structure

```
d:\aws\
├── frontend/                  # React + Vite + TypeScript + Tailwind frontend
│   ├── public/                # Brand favicon & custom winter donation hero SVG
│   └── src/
│       ├── components/        # BrandLogo, StatusBadge, TrackingTimeline, NotificationBell, ImageUploader
│       ├── context/           # AuthContext (session & role state)
│       ├── hooks/             # useNotifications polling hook
│       ├── layouts/           # PublicLayout & role-scoped DashboardLayout
│       ├── pages/             # Public (7), Donor (7), Shelter (6), Volunteer (6), Admin (8)
│       ├── services/          # Typed REST API client
│       ├── types/             # Domain TypeScript interfaces
│       └── utils/             # Formatters & CSV export
├── backend/                   # Python Lambda handlers & dual-mode AWS/local services
│   ├── functions/             # auth, donations, requests, matching, volunteers, admin, notifications, public, router
│   ├── models/                # Pydantic validation models & domain enums
│   ├── services/              # DynamoDB adapter, SQLite adapter, Cognito/JWT auth, matching engine, S3, SNS
│   ├── utils/                 # Config, CloudWatch JSON logger, CORS responses, privacy projections
│   ├── local_server.py        # FastAPI proxy wrapping the AWS Lambda router
│   └── requirements.txt
├── infrastructure/            # AWS SAM template (Lambda + Amplify), bootstrap scripts & IAM policies
├── docs/                      # Architecture, API reference, AWS setup, and deployment guides
├── tests/                     # End-to-end pytest & DynamoDB/S3/SNS integration tests
├── amplify.yml                # AWS Amplify Hosting build spec (monorepo appRoot: frontend)
├── docker-compose.yml         # LocalStack open-source local AWS stack (DynamoDB, S3, SNS, Lambda)
├── .env.example
└── README.md
```

---

## Environment Variables

Copy `.env.example` to `.env` for custom configuration:

| Variable | Default (Local) | Description |
|---|---|---|
| `STORAGE_BACKEND` | `local` | `local` (SQLite adapter) or `aws` (DynamoDB) |
| `AUTH_MODE` | `local` | `local` (HS256 JWT) or `cognito` (Cognito JWKS) |
| `NOTIFICATION_MODE` | `local` | `local` or `aws` (SNS topic publish) |
| `UPLOAD_MODE` | `local` | `local` or `s3` (private S3 bucket) |
| `AWS_REGION` | `ap-south-1` | AWS deployment region |
| `AWS_ENDPOINT_URL` | `""` | Optional local AWS endpoint (`http://127.0.0.1:4566` for LocalStack / Moto) |
| `DYNAMODB_TABLE_PREFIX` | `blanket-run-dev` | Prefix for DynamoDB tables |
| `COGNITO_USER_POOL_ID` | `""` | Cognito User Pool ID |
| `COGNITO_APP_CLIENT_ID` | `""` | Cognito App Client ID |
| `SNS_TOPIC_ARN` | `""` | SNS Topic ARN for event alerts |
| `S3_BUCKET_NAME` | `""` | Private S3 media bucket |
| `AUTO_SEED_DEMO` | `true` | Seeds clearly labeled sample hackathon data when local DB is empty |

---

## Local Installation & Running

### 1. Backend Setup
```powershell
python -m venv backend\.venv
backend\.venv\Scripts\pip.exe install -r backend\requirements.txt
backend\.venv\Scripts\python.exe -m uvicorn backend.local_server:app --host 127.0.0.1 --port 8000
```

### 2. Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**.

### 3. Sample Hackathon Demo Accounts
Click any quick-login button on `/login`, or use:
- **Donor:** `donor@blanketrun.org` / `Warmth2026!`
- **Shelter:** `shelter@blanketrun.org` / `Warmth2026!`
- **Volunteer:** `volunteer@blanketrun.org` / `Warmth2026!`
- **Admin:** `admin@blanketrun.org` / `AdminWarmth2026!`

---

## Running Automated Tests

```powershell
d:\aws\backend\.venv\Scripts\pytest.exe -v tests\
```

This runs both local workflow tests (`tests/test_workflows.py`) and real `boto3` DynamoDB/S3/SNS/Lambda integration tests (`tests/test_aws_dynamodb_integration.py`).

---

## AWS Deployment & Further Docs

- [System Architecture](docs/architecture.md)
- [API Documentation](docs/api-documentation.md)
- [AWS Setup Guide](docs/aws-setup.md)
- [Deployment Instructions](docs/deployment.md)

## Future Enhancements

- SMS alerts via Amazon SNS / Pinpoint for urgent winter cold-snap alerts
- Geolocation radius routing optimization using Amazon Location Service
- Recurring winter clothing drive scheduling for schools and corporate donors
