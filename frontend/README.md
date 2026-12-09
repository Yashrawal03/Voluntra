# 🚀 Voluntra Frontend — AI-Powered Volunteer Management Platform

[![Next.js](https://img.shields.io/badge/Next.js-15_App_Router-black?logo=next.js)](https://nextjs.org/)
[![React](https://img.shields.io/badge/React-19-blue?logo=react)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-blue?logo=typescript)](https://www.typescriptlang.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-v3.4-38bdf8?logo=tailwind-css)](https://tailwindcss.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Voluntra** is an enterprise-grade, AI-powered volunteer management platform designed to connect passionate volunteers, non-profit organizations, and institutions across India. Powered by modern Next.js 15 App Router, TypeScript, and Tailwind CSS, Voluntra offers seamless AI skill matching, digital QR volunteer ID cards, instant verified PDF certificate ledgers, and role-scoped command studios.

---

## 🌟 Key Features

### 🤝 Volunteer Portal (`/dashboard`)
- **AI-Powered Skill Matching**: Machine learning recommendation engine that matches volunteer backgrounds with active event role requirements.
- **Digital Volunteer ID Card**: Verified digital credential complete with unique QR code for instant event venue check-in.
- **Instant Verified PDF Certificates**: Automated certificate generation awarded upon drive completion.
- **My Applications Tracker**: Real-time status monitoring (`pending`, `accepted`, `completed`, `cancelled`) with application withdrawal capability.
- **AI Chat Assistant Studio**: 24/7 role-scoped AI assistant for platform guidance and role preparation.

### 🎪 Organizer Studio (`/organizer/dashboard`)
- **Event Management**: Create, edit, and publish volunteer drives with multi-step wizards and role capacity slots.
- **AI Event Description Generator**: Instant AI generation of structured event descriptions based on titles and categories.
- **Candidate Application Review**: Review volunteer applicants sorted by AI match scores with one-click approval/rejection.
- **AI Email Generator Studio**: Compose customized recruitment, approval, and event reminder email drafts.
- **Impact Analytics**: Turnout ratios, category distribution, and volunteer hours statistics.

### 👑 Admin Control Console (`/admin/dashboard`)
- **Dedicated Admin Security Login**: Accessible via `/admin/login` with strict RBAC enforcement (HTTP 403 fallback).
- **Master User Directory**: Filter, search, suspend, or delete accounts across Volunteers, Organizers, and Admins.
- **Events Moderation**: Monitor and moderate all published community drives.
- **System Audit Logs**: Immutably track administrative actions, user logins, and IP addresses.
- **AI Executive Insights**: High-level platform health analysis and turnout predictions.

---

## 🛠️ Technology Stack

- **Framework**: [Next.js 15](https://nextjs.org/) (App Router, Server Components, Turbopack)
- **UI & Components**: [React 19](https://react.dev/), [Tailwind CSS](https://tailwindcss.com/), [shadcn/ui](https://ui.shadcn.com/), [Framer Motion](https://www.framer.com/motion/)
- **Icons**: [Lucide Icons](https://lucide.dev/)
- **State Management & Data Fetching**: [TanStack Query v5](https://tanstack.com/query/latest) (React Query), [Zustand](https://zustand-demo.pmnd.rs/) (Client Stores)
- **HTTP Client**: [Axios Client](https://axios-http.com/) with automated bearer token insertion & silent JWT token rotation
- **Forms & Validation**: [React Hook Form](https://react-hook-form.com/), [Zod Validation Schemas](https://zod.dev/)
- **Theme Support**: [next-themes](https://github.com/pacocoursey/next-themes) (Dark Mode, Light Mode, System)
- **Toasts & Feedback**: [Sonner](https://sonner.emilkowal.si/)

---

## 📂 Architecture & Folder Structure

```text
frontend/
├── public/
│   ├── manifest.json              # Progressive Web App Manifest
│   ├── favicon.ico
│   └── og-image.jpg
├── src/
│   ├── app/
│   │   ├── (public)/              # Public Marketing & Auth Group
│   │   │   ├── login/
│   │   │   ├── register/
│   │   │   ├── forgot-password/
│   │   │   ├── reset-password/
│   │   │   └── verify-email/
│   │   ├── (volunteer)/           # Volunteer Portal Routes
│   │   │   ├── dashboard/
│   │   │   ├── events/
│   │   │   ├── applications/
│   │   │   ├── certificates/
│   │   │   ├── id-card/
│   │   │   ├── notifications/
│   │   │   └── ai-assistant/
│   │   ├── (organizer)/           # Organizer Studio Routes
│   │   │   └── organizer/
│   │   │       ├── dashboard/
│   │   │       ├── events/
│   │   │       ├── applications/
│   │   │       ├── analytics/
│   │   │       └── ai-assistant/
│   │   ├── (admin)/               # Admin Master Console
│   │   │   └── admin/
│   │   │       ├── dashboard/
│   │   │       ├── users/
│   │   │       ├── volunteers/
│   │   │       ├── organizers/
│   │   │       ├── audit-logs/
│   │   │       └── ai-insights/
│   │   ├── admin/login/           # Dedicated Admin Login
│   │   ├── unauthorized/          # 403 Forbidden Fallback
│   │   ├── layout.tsx             # Root SEO Layout & Font Provider
│   │   ├── page.tsx               # SaaS Landing Page (11 Sections)
│   │   ├── robots.ts              # Robots SEO Policy
│   │   └── sitemap.ts             # Dynamic XML Sitemap
│   ├── components/
│   │   ├── common/                # Shared Header, Sidebar, Breadcrumbs
│   │   ├── guards/                # AuthGuard, RoleGuard, GuestGuard
│   │   ├── landing/               # 11 SaaS Landing Page Sections
│   │   └── ui/                    # Base UI Primitives (Button, Card, Input)
│   ├── config/
│   │   ├── constants.ts           # Storage Keys & API Endpoints
│   │   ├── env.config.ts          # Zod Environment Validation
│   │   ├── navigation.ts         # Navigation items for all roles
│   │   └── routes.ts              # Strongly Typed Route Maps
│   ├── features/                  # Feature Modules
│   │   ├── auth/                  # Auth Schemas & Service
│   │   ├── volunteer/             # Volunteer API Service
│   │   ├── organizer/             # Organizer API Service
│   │   └── admin/                 # Admin API Service
│   ├── lib/
│   │   ├── axios.ts               # Axios client with JWT refresh
│   │   ├── formatters.ts          # Date & currency formatters
│   │   └── utils.ts               # Tailwind class merge helpers
│   ├── providers/                 # React Query, NextThemes, Auth Providers
│   ├── stores/                    # Zustand Stores (Auth, Sidebar, Notifications)
│   ├── styles/                    # Tailwind HSL CSS Variables
│   └── types/                     # TypeScript Interface Definitions
```

---

## ⚡ Quick Start & Setup

### Prerequisites
- **Node.js**: `v18.17.0` or higher
- **npm** or **pnpm**
- Running **Voluntra FastAPI Backend** on `http://localhost:8000`

### 1. Installation
```bash
# Clone repository
cd d:/Voluntra/frontend

# Install dependencies
npm install
```

### 2. Environment Configuration
Create a `.env.local` file in `frontend/`:
```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_APP_NAME=Voluntra
NEXT_PUBLIC_APP_URL=http://localhost:3000
```

### 3. Local Development
```bash
# Start Next.js development server
npm run dev
```
Open [http://localhost:3000](http://localhost:3000) in your browser.

---

## 📦 Production Build & Vercel Deployment

```bash
# Execute production TypeScript compilation & static generation
npm run build

# Start production preview server
npm run start
```

### Deploying to Vercel
1. Push your repository to GitHub / GitLab / Bitbucket.
2. Import project into Vercel Dashboard.
3. Set **Framework Preset** to `Next.js`.
4. Configure Environment Variables (`NEXT_PUBLIC_API_BASE_URL`).
5. Click **Deploy**.

---

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
