# Implementation notes

## API routes
- POST `/api/auth/login` — OAuth2 form login; username field is the email.
- GET `/api/auth/me` — current account.
- GET `/api/dashboard` — summary counts.
- GET/POST `/api/employees` — employee list/create.
- GET/POST `/api/shifts` — shift templates.
- POST `/api/shifts/assign` — assign a shift to an employee/date.
- POST `/api/attendance/check-in` — employee check-in (optional lat/lng query params).
- POST `/api/attendance/check-out` — employee check-out.
- GET `/api/attendance?day=YYYY-MM-DD` — manager attendance report.
- GET/POST `/api/leaves` — list/apply leave.
- POST `/api/leaves/{id}/decision?decision=APPROVED|REJECTED` — manager decision.
- POST `/api/payroll/generate` — create draft payroll.
- GET `/api/payroll` and `/api/payroll/{id}` — payroll runs/details.
- POST `/api/payroll/{id}/finalize` — finalize payroll.

## Known MVP boundaries
This is a runnable starter product, not yet a compliance-certified HR/payroll package. It needs additional work before production use:
- Employee edit/deactivate endpoints and account password reset
- Manager/employee account provisioning workflow and employee self-service leave form UI
- Employee payslip PDF generation and employee-only payslip authorization
- Leave balance accrual and overlap checks
- Attendance correction/approval workflow, geofence enforcement and timezone-aware overnight shifts
- Payroll proration, paid/unpaid leave, overtime policy, statutory deductions and approval/audit history
- Alembic migrations, automated test coverage, rate limiting, email notifications and security review
- Enforce per-role access to employee records and payroll exports more granularly

Do not use sample bootstrap credentials in production. Set a unique secret and a strong bootstrap password.
