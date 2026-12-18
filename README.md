# Wild Leaf Café HRMS

A responsive HRMS MVP for a single café with 10–30 employees.

## Included
- Owner/admin/manager/employee roles
- Employee directory and employee creation
- Mobile-friendly check-in/check-out
- Shift creation and assignment
- Leave requests and manager approval
- Monthly payroll draft generation and payslip view
- Dashboard summaries
- PostgreSQL + SQLAlchemy + Alembic-ready backend
- React + TypeScript + Vite frontend
- Docker Compose for local PostgreSQL and API

## Important payroll note
Payroll calculations in this MVP are configurable gross-to-net calculations, not a certified statutory payroll engine. Before paying employees, configure and validate applicable minimum wages, overtime, PF, ESI, professional tax, TDS, leave, and other state/central requirements with a qualified payroll professional. The sample deduction field is manually configured; it does not calculate statutory liabilities automatically.

## Quick start (Docker)
1. Install Docker Desktop.
2. Copy `.env.example` to `.env` and replace `SECRET_KEY`.
3. Run `docker compose up --build`.
4. API docs: http://localhost:8000/docs
5. Frontend: run locally using the steps below.

## Local backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Set DATABASE_URL and SECRET_KEY in backend/.env
uvicorn app.main:app --reload
```

## Local frontend
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173.

## First owner account
Set `BOOTSTRAP_ADMIN_EMAIL` and `BOOTSTRAP_ADMIN_PASSWORD` in the backend environment before first startup. The application creates this account if it does not already exist. Change the password after first login.

## Mobile attendance
Open the frontend on the employee's phone using the same network/deployed URL. Browser location permission is optional; if granted, coordinates are submitted with the attendance event. Server time is authoritative. This MVP does not claim GPS is tamper-proof or provide device attestation/geofencing enforcement.

## Production checklist
- HTTPS and secure reverse proxy
- Strong unique secret key and managed secrets
- Managed PostgreSQL with automated backups
- Restrict CORS to deployed frontend domain
- Configure SMTP/SMS provider if notifications are needed
- Add rate limiting, audit review, retention policy, and restore testing
- Review role permissions and payroll rules
- Add automated tests and security review before real employee data is entered

## Deploy to the web
See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for the step-by-step GitHub + Render + Vercel deployment guide.
