# Blanket Run — System Architecture

## Overview

Blanket Run is designed as a cloud-native, dual-mode serverless architecture:

1. **AWS Production Mode**: Runs on Amazon API Gateway, AWS Lambda (Python 3.12), Amazon DynamoDB, Amazon Cognito, Amazon S3, Amazon SNS, Amazon CloudWatch, and AWS Amplify Hosting.
2. **Local Development Mode**: Runs the exact same Lambda handler router (`backend/functions/router.py`) inside a local FastAPI ASGI gateway (`backend/local_server.py`) backed by a thread-safe SQLite repository (`backend/services/local_db_adapter.py`) that mirrors DynamoDB atomic transactions and conditional writes without requiring AWS credentials.

## High-Level Architecture Diagram

```
                 +-----------------------------------+
                 |     React + TypeScript + Vite     |
                 |     (AWS Amplify Hosting / CDN)   |
                 +-----------------+-----------------+
                                   | HTTPS + Bearer JWT
                                   v
+--------------------+    +--------+---------+    +-----------------------+
|   Amazon Cognito   |<-->|  API Gateway     |    |    Amazon S3          |
| (User Pool & RBAC) |    |  REST Proxy      |    | (Private Media Store) |
+--------------------+    +--------+---------+    +-----------+-----------+
                                   |                          ^
                                   v                          | Presigned/Put
                          +--------+---------+                |
                          |   AWS Lambda     |----------------+
                          | (Python Router)  |
                          +---+----+----+----+
                              |    |    |
           +------------------+    |    +------------------+
           v                       v                       v
+----------+---------+   +---------+--------+   +----------+---------+
|  Amazon DynamoDB   |   |    Amazon SNS    |   | Amazon CloudWatch  |
| (Atomic Transact)  |   | (Event Alerts)   |   | (JSON Structured   |
+--------------------+   +------------------+   |  Logs & Metrics)   |
                                                +--------------------+
```

## Core Design Patterns

### 1. Atomic Matching & Duplicate Prevention
- Matching uses `TransactWriteItems` (in DynamoDB) or `BEGIN IMMEDIATE` conditional SQL updates (in local SQLite):
  - Decrements `Donations.available_quantity` only if `available_quantity >= allocated_quantity`.
  - Decrements `ShelterRequests.remaining_quantity` only if `remaining_quantity >= allocated_quantity`.
  - Creates a `Matches` record only if `match_id` does not exist.
- Volunteer pickup claiming atomically verifies `status == 'Matched'` and `volunteer_id` is unset before creating `VolunteerAssignments`.

### 2. Privacy & Role-Based Access Control
- Public APIs (`/api/public/stats`, `/api/requests/open`, `/api/donations/available`) strip emails, phone numbers, and exact street addresses.
- Volunteer unclaimed task lists (`/api/volunteer/tasks`) expose city/neighborhood area only.
- Exact pickup/shelter addresses and contact numbers unlock solely in `/api/volunteer/assignments` for the volunteer who claimed that assignment.
- Every protected endpoint validates JWT signatures (Cognito RS256 JWKS or local HS256) and verifies `account_status == 'active'` against the database.
