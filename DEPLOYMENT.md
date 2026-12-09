# Voluntra Production Deployment Guide (Vercel + Railway)

This guide walks through deploying **Voluntra** (Next.js frontend on **Vercel** and FastAPI + PostgreSQL backend on **Railway**).

---

## 1. Push to GitHub

If your project is not yet in a GitHub repository, initialize Git and push:

```bash
git init
git add .
git commit -m "chore: prepare project for production deployment"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

---

## 2. Deploy Database & Backend to Railway

1. **Create a Project on Railway:**
   - Go to [railway.app](https://railway.app/) and click **New Project**.
   - Select **Deploy from GitHub repo** and choose your Voluntra repository.

2. **Add a PostgreSQL Database:**
   - Inside your Railway project, click **+ New** -> **Database** -> **Add PostgreSQL**.
   - Once provisioned, open the PostgreSQL service -> **Variables** tab and copy the `DATABASE_URL`.
   - *Note:* The FastAPI backend uses `asyncpg`. If Railway provides `postgresql://...`, update the scheme to `postgresql+asyncpg://...` when setting `DATABASE_URL` in the backend service.

3. **Configure the Backend Service:**
   - Click on your GitHub repo service -> **Settings** -> **Root Directory** and set it to `backend`.
   - Railway will automatically detect `backend/Dockerfile` and run `backend/scripts/entrypoint.sh` (which executes Alembic migrations and starts Gunicorn/Uvicorn on `$PORT`).
   - Go to the **Variables** tab and add the required environment variables (see `backend/.env.example`):
     - `APP_ENV=production`
     - `DATABASE_URL=postgresql+asyncpg://<user>:<password>@<host>:<port>/<db>`
     - `JWT_SECRET_KEY=<generate-a-strong-256-bit-secret>`
     - `CORS_ORIGINS=https://<your-vercel-app>.vercel.app` (update this once Vercel is deployed)
     - `GOOGLE_CLIENT_ID=<your-google-client-id>`
     - `GOOGLE_CLIENT_SECRET=<your-google-client-secret>`
     - `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET` (if using media uploads)
     - `RESEND_API_KEY`, `RESEND_FROM_EMAIL`, `RESEND_FROM_NAME` (if using email)
     - `AI_PROVIDER`, `OPENAI_API_KEY` / `GEMINI_API_KEY` (for AI features)
   - Deploy and copy your live Railway backend URL (e.g., `https://voluntra-backend.up.railway.app`).

---

## 3. Deploy Frontend to Vercel

1. **Import Repository:**
   - Go to [vercel.com](https://vercel.com/) and click **Add New...** -> **Project**.
   - Import your Voluntra GitHub repository.

2. **Configure Project Settings:**
   - Set **Root Directory** to `frontend`.
   - **Framework Preset** will auto-detect **Next.js** (also configured in `frontend/vercel.json`).

3. **Add Environment Variables:**
   In Vercel **Settings** -> **Environment Variables**, add (see `frontend/.env.example`):
   - `NEXT_PUBLIC_APP_NAME=Voluntra`
   - `NEXT_PUBLIC_API_URL=https://<your-railway-backend-url>/api/v1`
   - `NEXT_PUBLIC_SITE_URL=https://<your-vercel-app>.vercel.app`
   - `NEXT_PUBLIC_ENABLE_AI_ASSISTANT=true`

4. **Deploy & Update Backend CORS:**
   - Click **Deploy**.
   - Once deployed, copy your live Vercel URL (e.g., `https://voluntra.vercel.app`).
   - Go back to Railway -> Backend Service -> **Variables** and set `CORS_ORIGINS` to your live Vercel URL (comma-separated if you have multiple domains).

---

## 4. Update Google Cloud Console (OAuth)

If using Google OAuth:
1. Open the [Google Cloud Console](https://console.cloud.google.com/) -> **APIs & Services** -> **Credentials**.
2. Select your OAuth 2.0 Client ID.
3. Under **Authorized JavaScript origins**, add:
   - `https://<your-vercel-app>.vercel.app`
4. Under **Authorized redirect URIs**, add your production callback URL (e.g., `https://<your-vercel-app>.vercel.app/api/auth/callback/google` or your backend OAuth callback URL).
5. Click **Save**.
