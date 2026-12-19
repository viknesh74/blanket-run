# Blanket Run — REST API Documentation

Base URL (Local): `http://127.0.0.1:8000`
Base URL (AWS): `https://<api-id>.execute-api.<region>.amazonaws.com/<stage>`

All protected endpoints require `Authorization: Bearer <token>`.

## Public Endpoints
- `GET /api/public/health` — Service health & active backend/auth adapter status.
- `GET /api/public/stats` — Live aggregated totals, category distribution, and monthly trends.
- `POST /api/public/contact` — Submit a public contact inquiry (`name`, `email`, `subject`, `message`).

## Authentication & Profile
- `POST /api/auth/register` — Register a `donor`, `shelter`, or `volunteer` (`admin` blocked publicly).
- `POST /api/auth/login` — Authenticate and receive JWT + sanitized user profile.
- `GET /api/auth/me` — Fetch authenticated user profile.
- `PUT /api/auth/profile` — Update own name, phone, address, city, shelter, or vehicle details.

## Donations (Donor / Authorized Parties)
- `POST /api/donations` — `[donor]` Create donation (`category`, `quantity`, `condition`, `pickup_location`, `auto_match`, optional `preferred_request_id`, `image_url`).
- `GET /api/donations/my` — `[donor]` Paginated list of donor's donations and match summaries.
- `GET /api/donations/available` — Publicly sanitized list of available donations (city area only).
- `GET /api/donations/{donationId}` — `[donor owner | matched shelter | assigned volunteer | admin]` Details and matches.
- `PUT /api/donations/{donationId}` — `[donor owner | admin]` Update quantity (must be >= allocated), condition, or location.
- `POST /api/donations/{donationId}/cancel` — `[donor owner | admin]` Cancel uncollected donation and release any `Matched` allocations.

## Shelter Requests & Confirmations
- `POST /api/requests` — `[shelter]` Create winter supply request with urgency (`critical` | `high` | `medium` | `low`).
- `GET /api/requests/my` — `[shelter]` List own shelter requests.
- `GET /api/requests/open` — Publicly sanitized open requests (no phone or street address).
- `GET /api/requests/{requestId}` — Request details (`owner`/`admin` full, others sanitized).
- `PUT /api/requests/{requestId}` — `[shelter owner | admin]` Update open request.
- `POST /api/requests/{requestId}/cancel` — `[shelter owner | admin]` Cancel uncollected request.
- `GET /api/shelter/matches` — `[shelter]` List incoming matches and volunteer progress.
- `POST /api/shelter/matches/{matchId}/confirm` — `[shelter owner | admin]` Confirm physical delivery receipt.

## Matching Engine
- `GET /api/matches` — Role-scoped match listing.
- `GET /api/matches/candidates` — `[admin | shelter | donor]` Find available donations matching a category or request.
- `POST /api/matches/run` — `[admin | donor | shelter]` Execute priority + proximity matching engine.
- `POST /api/matches/allocate` — `[admin | donor]` Atomically allocate a specific donation to a specific request.
- `GET /api/matches/{matchId}` — `[involved party | admin]` Match status & assignment tracking.

## Volunteer Logistics
- `GET /api/volunteer/tasks` — `[volunteer | admin]` Unclaimed `Matched` pickups (sanitized city area only).
- `POST /api/volunteer/tasks/{matchId}/accept` — `[volunteer]` Atomically claim pickup assignment.
- `GET /api/volunteer/assignments` — `[volunteer]` Claimed assignments with authorized pickup & delivery contacts.
- `PATCH /api/volunteer/assignments/{assignmentId}/pickup` — `[volunteer owner]` Mark pickup `collected`.
- `PATCH /api/volunteer/assignments/{assignmentId}/delivery` — `[volunteer owner]` Mark `in_transit` or `delivered` with optional `proof_image_url` and `notes`.
- `GET /api/volunteer/stats` — `[volunteer]` Contribution counts and delivered unit totals.

## Admin Management
- `GET /api/admin/stats` — `[admin]` Full platform analytics + recent audit logs.
- `GET /api/admin/users` — `[admin]` Paginated user list filterable by `role`, `account_status`, `verification_status`.
- `PATCH /api/admin/users/{userId}` — `[admin]` Suspend/reactivate account or verify/reject shelter (writes `AuditLogs`).
- `GET /api/admin/donations` — `[admin]` Platform-wide donations.
- `GET /api/admin/requests` — `[admin]` Platform-wide shelter requests.
- `GET /api/admin/deliveries` — `[admin]` All matches & volunteer assignments.
- `POST /api/admin/matches/{matchId}/assign` — `[admin]` Assign an active volunteer to an unclaimed match.
- `GET /api/admin/reports` — `[admin]` Analytics, volunteer leaderboard, contact inquiries, and audit logs.

## Notifications & Uploads
- `GET /api/notifications` — Authenticated user notifications and `unread_count`.
- `POST /api/notifications/{notificationId}/read` — Mark notification read.
- `POST /api/notifications/read-all` — Mark all notifications read.
- `POST /api/uploads/image` — Validate & upload JPEG/PNG/WebP image (`<= 5 MB`) to S3 or local store.
- `POST /api/uploads/presign` — Issue S3 presigned `PUT` URL when `UPLOAD_MODE=s3`.
