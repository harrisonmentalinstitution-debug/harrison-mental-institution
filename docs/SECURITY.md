# Security & Compliance

Harrison Mental Institution is built with healthcare-grade security in mind and a
compliance-ready architecture (HIPAA / GDPR-aware, adaptable to deployment region).

## Authentication & sessions

- **Password policy**: minimum 10 chars, upper/lowercase, digit and symbol.
- **Hashing**: bcrypt with a SHA-256 pre-hash (supports arbitrary-length passwords,
  no silent 72-byte truncation).
- **JWT**: short-lived access tokens + rotating refresh tokens. Refresh tokens are
  stored hashed server-side and revoked on rotation, logout, or password reset.
- **2FA**: TOTP (authenticator apps) with single-use hashed backup codes.
- **OAuth**: Google and Microsoft sign-in.
- **Session/device tracking**: login history and device records; "revoke all
  sessions" invalidates every refresh token.

## Authorization (RBAC)

- Seven roles: patient, therapist, psychiatrist, psychologist, receptionist,
  administrator, super administrator.
- Fine-grained permissions (`resource:action`) mapped to roles and enforced via
  dependency guards (`require_roles`, `require_permissions`, `require_admin`).
- Assessment reports are **only** visible to patients after clinician/admin approval.

## Data protection

- **Encryption in transit**: TLS at the gateway; HSTS in production.
- **Messaging**: supports a client-side encryption envelope (`ciphertext`+`nonce`);
  the server can store ciphertext without plaintext.
- **Security headers**: `X-Content-Type-Options`, `X-Frame-Options`,
  `Referrer-Policy`, `Permissions-Policy`, and HSTS.
- **Audit logging**: privileged and sensitive actions are recorded with actor, IP,
  user agent and metadata (`/admin/audit-logs`).
- **Consent**: terms acceptance timestamp and marketing opt-in captured per user.
- **Data retention**: models designed to support retention/deletion policies.

## Clinical safety

- Assessments are **screening tools only** — never diagnostic. The disclaimer is
  enforced in the API, PDFs, emails, and throughout the UI.
- The mandatory review workflow guarantees a licensed professional reviews every
  submission before any result reaches a patient.
- The customer-support AI is **crisis-aware**: it detects crisis language, responds
  with empathy, directs users to emergency resources, and escalates to human support.
  It never diagnoses or interprets scores.

## Operational security

- Rate-limit configuration for auth and general endpoints.
- Global exception handling avoids leaking internals; unexpected errors return a
  generic message while logging full detail server-side.
- Non-root container users; healthchecks; least-privilege service scopes.

## Responsible disclosure

Report vulnerabilities to security@harrison.health. Please do not open public
issues for security matters.
