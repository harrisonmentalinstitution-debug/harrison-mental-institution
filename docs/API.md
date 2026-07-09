# API Guide

Base URL: `http://localhost:8000`  ·  Versioned prefix: `/api/v1`
Interactive docs (OpenAPI/Swagger): `http://localhost:8000/api/docs`
ReDoc: `http://localhost:8000/api/redoc`

All errors share the envelope:

```json
{ "error": { "code": "not_found", "message": "…", "details": null } }
```

## Authentication

| Method | Path                          | Description                          |
|--------|-------------------------------|--------------------------------------|
| POST   | `/auth/register`              | Create a patient account             |
| POST   | `/auth/login`                 | Login → access + refresh + user      |
| POST   | `/auth/refresh`               | Rotate refresh → new access token    |
| POST   | `/auth/logout`                | Revoke a refresh token               |
| POST   | `/auth/verify-email`          | Verify email via token               |
| POST   | `/auth/forgot-password`       | Send reset link                      |
| POST   | `/auth/reset-password`        | Reset password via token             |
| POST   | `/auth/change-password`       | Change password (authenticated)      |
| POST   | `/auth/2fa/setup`             | Begin TOTP setup (returns QR)        |
| POST   | `/auth/2fa/confirm?secret=`   | Confirm TOTP → backup codes          |
| POST   | `/auth/2fa/disable`           | Disable 2FA                          |
| GET    | `/auth/{google,microsoft}/authorize` | OAuth redirect start          |

Send the access token as `Authorization: Bearer <token>`.

## Assessments (flagship)

| Method | Path                                             | Role         |
|--------|--------------------------------------------------|--------------|
| GET    | `/assessments/templates`                         | public       |
| GET    | `/assessments/templates/{slug}`                  | public       |
| POST   | `/assessments/submissions/start`                 | patient      |
| PATCH  | `/assessments/submissions/{id}/save`             | owner        |
| POST   | `/assessments/submissions/{id}/submit`           | owner        |
| GET    | `/assessments/submissions/mine`                  | patient      |
| GET    | `/assessments/submissions/{id}/report.pdf`       | owner*/reviewer |
| GET    | `/assessments/review/queue`                      | reviewer     |
| POST   | `/assessments/review/{id}/claim`                 | reviewer     |
| POST   | `/assessments/review/{id}/action`                | reviewer     |

\* patients can only download **after** approval. Review actions:
`approve`, `reject`, `request_info`, `comment`, `recommend_appointment`.

## Other domains

- **Users**: `/me`, `/me` (PATCH), `/me/therapist-profile`, `/specialists`.
- **Appointments**: `/appointments` (CRUD-ish), `/appointments/availability/{therapist_id}`,
  `/appointments/me/availability`.
- **Messaging**: `/messaging/conversations`, `.../messages`, `.../read`.
- **Clinical**: `/clinical/{mood,journal,medications,documents,session-notes,treatment-plans}`.
- **Content (public)**: `/services`, `/blog`, `/resources`, `/faqs`, `/testimonials`,
  `/careers`, `/contact`.
- **CMS (admin)**: `/cms/{services,blog,resources,faqs,testimonials,careers}`.
- **Payments**: `/payments/{packages,checkout,invoices}`, `/payments/webhook/*`,
  `/payments/{id}/refund`.
- **AI**: `/ai/support/chat` (public), `/ai/admin/run` (admin suite).
- **Analytics**: `/analytics/overview`, `/analytics/report`, `/analytics/report.pdf`.
- **Admin**: `/admin/{users,roles,permissions,audit-logs,contact-requests,settings,email-templates}`.
- **Notifications**: `/notifications`, `/notifications/unread-count`, `/notifications/read-all`.

## Example: full assessment workflow

```bash
# 1. Login
TOKEN=$(curl -s localhost:8000/api/v1/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"patient@harrison.health","password":"Passw0rd!User"}' | jq -r .access_token)

# 2. Start a submission
SID=$(curl -s localhost:8000/api/v1/assessments/submissions/start \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"template_slug":"depression-screening"}' | jq -r .id)

# 3. Submit answers (all "Agree")
# ...build {question_id: 4} map from /assessments/templates/depression-screening...
curl -s localhost:8000/api/v1/assessments/submissions/$SID/submit \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"answers": {"1":4,"2":4}}'

# 4. Reviewer approves (as therapist@harrison.health) → report released
```
