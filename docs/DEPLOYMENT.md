# Cloud deployment guide (Render + Vercel)

This is the recommended path for an initial shared web test. You do not need to run the application on your own computer after deployment.

## A. Push the project to GitHub

1. Create a new **private** GitHub repository named `wild-leaf-cafe-hrms`.
2. Extract the project ZIP on your computer.
3. Open PowerShell in the extracted `wild-leaf-hrms` folder.
4. Run:

```powershell
git init
git add .
git commit -m "Initial Wild Leaf Café HRMS"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/wild-leaf-cafe-hrms.git
git push -u origin main
```

Do not commit `.env` or real employee information. The provided `.gitignore` excludes `.env`.

## B. Create the PostgreSQL database on Render

1. Sign in at https://render.com/ and connect GitHub.
2. Create a new **PostgreSQL** database.
3. Name it `wild-leaf-hrms-db`.
4. Choose a region close to your expected users (for example, Singapore for India users, if available).
5. For shared testing with real attendance data, choose a paid plan with backups. Free database availability, expiry, storage, and backup limits can change.
6. After creation, copy the **Internal Database URL**. Keep it private.

## C. Deploy the FastAPI backend on Render

1. In Render, choose **New + → Web Service** and select the GitHub repository.
2. Set **Root Directory** to `backend`.
3. Runtime: `Python`.
4. Build Command:

```bash
pip install -r requirements.txt
```

5. Start Command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

6. Add these Environment Variables in Render:

| Key | Value |
|---|---|
| `DATABASE_URL` | Internal Database URL from your Render PostgreSQL service |
| `SECRET_KEY` | A newly generated long random secret (32+ characters) |
| `BOOTSTRAP_ADMIN_EMAIL` | Your actual owner/admin email |
| `BOOTSTRAP_ADMIN_PASSWORD` | A strong unique initial password |
| `CORS_ORIGINS` | `https://YOUR-FRONTEND.vercel.app` |

Do not use the example password from README in a public deployment.

7. Deploy. When it is live, test `https://YOUR-BACKEND.onrender.com/api/health` and confirm it reports `healthy`.

## D. Deploy the React frontend on Vercel

1. Sign in at https://vercel.com/ and import the same GitHub repository.
2. Set **Root Directory** to `frontend`.
3. Framework preset: `Vite`.
4. Build Command: `npm run build`.
5. Output Directory: `dist`.
6. Add Environment Variable:

| Key | Value |
|---|---|
| `VITE_API_URL` | `https://YOUR-BACKEND.onrender.com/api` |

7. Deploy. Open the generated Vercel URL.

## E. Update CORS after frontend deployment

Copy the actual Vercel URL and update Render backend's `CORS_ORIGINS` to exactly that origin, including `https://` and with no trailing slash. Redeploy/restart the backend.

## F. Test with a small pilot group

1. Sign in as owner.
2. Add a test employee and assign a unique employee code.
3. Create individual user accounts for employees only after the account-provisioning workflow is implemented/verified.
4. Test on a phone browser and allow location permission if you want to test optional location capture.
5. Test attendance, shifts, leave and draft payroll using dummy data first.

## Important current MVP limitations

- The frontend currently provides an owner-oriented sign-in and management interface. Employee account creation is available through the employee API, but there is not yet a complete employee onboarding/password-reset/self-service UI.
- Payroll is a draft gross-to-net calculation. It is not statutory payroll software and must not be used to pay staff until Indian/state payroll rules and calculations are implemented and professionally validated.
- Do not enter Aadhaar, bank account details, tax identifiers, medical information, or real payroll data into this MVP.
- Before wider testing, implement stronger role-specific data access, password reset, audit trails, rate limiting, automated tests, database migrations, backups/restore checks, and security review.
- The application currently creates tables at startup for MVP convenience. Use Alembic migrations before production.
- Mobile location coordinates are optional and browser-provided; they are not tamper-proof GPS proof.

## Typical deploy flow for future code changes

Commit and push to GitHub. Render and Vercel can automatically redeploy when the main branch changes.
