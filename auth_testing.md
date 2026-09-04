# Custom Email/Password JWT Authentication Playbook for NIRVANA

Testing playbook for JWT authentication and role-based access control.

## Seed Credentials
- Control Room Admin: admin@nirvana.gov.in / AdminPassword@123 (role: admin)
- Field Responder: responder@nirvana.gov.in / ResponderPass@123 (role: responder)
- Citizen: citizen@nirvana.gov.in / CitizenPass@123 (role: citizen)

## Test Endpoints
- POST /api/auth/login
- POST /api/auth/register
- GET /api/auth/me
- POST /api/auth/logout
